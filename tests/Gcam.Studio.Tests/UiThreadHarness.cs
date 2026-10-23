using System.Collections.Concurrent;

namespace Gcam.Studio.Tests;

/// <summary>
/// Runs an async test body the way Studio runs a view model: one thread, one <see cref="SynchronizationContext"/>, every
/// continuation posted back to that thread and executed only while the body is waiting. Without it the continuations of
/// <c>Task.Yield</c> and <c>await</c> run on the thread pool and can interleave with a second property-change notification
/// that the UI thread would have delivered first (anomaly AN-18).
/// </summary>
internal static class UiThreadHarness
{
    private sealed class PumpContext : SynchronizationContext
    {
        private readonly BlockingCollection<(SendOrPostCallback Callback, object? State)> _queue = new();
        public override void Post(SendOrPostCallback d, object? state) => _queue.Add((d, state));
        public override void Send(SendOrPostCallback d, object? state) => d(state);
        public override SynchronizationContext CreateCopy() => this;
        public void Wake() => _queue.Add((static _ => { }, null));
        public void Pump(Task task, TimeSpan timeout)
        {
            var deadline = DateTime.UtcNow + timeout;
            while (!task.IsCompleted)
            {
                var left = deadline - DateTime.UtcNow;
                if (left <= TimeSpan.Zero) throw new TimeoutException($"The test body did not finish within {timeout.TotalSeconds:0} s.");
                if (_queue.TryTake(out var item, left)) item.Callback(item.State);
            }
        }
    }

    /// <summary>Starts <paramref name="body"/> on the calling thread under a single-threaded context and pumps until it completes.</summary>
    public static void Run(Func<Task> body, int timeoutSeconds = 60)
    {
        var previous = SynchronizationContext.Current;
        var context = new PumpContext();
        SynchronizationContext.SetSynchronizationContext(context);
        try
        {
            var task = body();
            task.ContinueWith(_ => context.Wake(), TaskScheduler.Default);
            context.Pump(task, TimeSpan.FromSeconds(timeoutSeconds));
            task.GetAwaiter().GetResult();
        }
        finally { SynchronizationContext.SetSynchronizationContext(previous); }
    }
}
