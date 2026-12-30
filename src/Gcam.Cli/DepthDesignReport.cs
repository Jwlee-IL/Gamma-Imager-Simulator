using Gcam.Simulation;

namespace Gcam.Cli;

/// <summary>Labels the range measured by one depth-design sweep.</summary>
internal static class DepthDesignReport
{
    internal static string Ranges(DepthDesignRow[] rows)
    {
        double range10 = DepthDesignStudy.FirstCrossingRangeMm(rows, 0.20, out bool nonMonotonic);
        double range20 = DepthDesignStudy.FirstCrossingRangeMm(rows, 0.40, out _);
        return $"  Depth FWHM first crossing (this mask): 20% of distance at ~{range10 / 1000:F2} m, 40% at ~{range20 / 1000:F2} m.\n"
            + "  If the threshold is not crossed, the swept endpoint is reported.\n"
            + (nonMonotonic ? "  Warning: non-monotonic FWHM/distance curve; later passing distances do not extend the first-crossing range.\n" : "");
    }
}
