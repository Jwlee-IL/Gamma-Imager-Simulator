using System.Text;
using System.Text.Json.Nodes;
using Gcam.EvidenceProbe;
using Gcam.Tests.Harness;

namespace Gcam.Tests;

public sealed class BackgroundSeedPinTests
{
    private const string WholeFilePin = "1de7a0c695314acd968e0a3910c2f41b44ad8d7ffd91b5907ac965942fbd1c82";
    private static byte[] Sidecar() => File.ReadAllBytes(RepoPaths.Sample("evidence/background-shape/pinned-v1-seedlists.json"));

    [Fact]
    public void Matches_AcceptsCurrentListsAndIgnoresUnrelatedLists()
    {
        byte[] current = File.ReadAllBytes(RepoPaths.Sample("evidence/seeds.json"));
        Assert.True(BackgroundSeedPin.Matches(current, WholeFilePin, Sidecar));
        var changed = JsonNode.Parse(current)!;
        changed["unrelated"] = new JsonArray(99, 103);
        Assert.True(BackgroundSeedPin.Matches(Encoding.UTF8.GetBytes(changed.ToJsonString()), WholeFilePin, Sidecar));
    }

    [Theory]
    [InlineData("BG_SELECTION16")]
    [InlineData("BG_VALIDATION32")]
    public void Matches_RefusesChangedUsedList(string name)
    {
        var changed = JsonNode.Parse(File.ReadAllBytes(RepoPaths.Sample("evidence/seeds.json")))!;
        Assert.True(BackgroundSeedPin.Matches(Encoding.UTF8.GetBytes(changed.ToJsonString()), WholeFilePin, Sidecar));
        changed[name]![1] = 99;
        Assert.False(BackgroundSeedPin.Matches(Encoding.UTF8.GetBytes(changed.ToJsonString()), WholeFilePin, Sidecar));
    }

    [Fact]
    public void Matches_TestsWholeFileBeforeLoadingSidecar()
    {
        // SHA-256 of the independently specified ASCII bytes "abc".
        Assert.True(BackgroundSeedPin.Matches("abc"u8.ToArray(),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            () => throw new InvalidOperationException("whole-file match must return first")));
    }
}
