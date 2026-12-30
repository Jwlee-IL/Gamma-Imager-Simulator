using System.Security.Cryptography;
using System.Text.Json;

namespace Gcam.EvidenceProbe;

/// <summary>The seed input accepted by the frozen background-shape recipes.</summary>
internal static class BackgroundSeedPin
{
    internal static bool Matches(byte[] seeds, string wholeFilePin, Func<byte[]> sidecar)
    {
        static string Hash(byte[] bytes) => Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
        if (Hash(seeds) == wholeFilePin) return true;
        using var pin = JsonDocument.Parse(sidecar());
        if (pin.RootElement.GetProperty("SourceWholeFileSha256").GetString() != wholeFilePin) return false;
        using var current = JsonDocument.Parse(seeds);
        using var canonical = new MemoryStream();
        using (var writer = new Utf8JsonWriter(canonical))
        {
            writer.WriteStartObject();
            // Canonical UTF-8 JSON: fixed ordinal key order, original integer array order, no whitespace.
            foreach (string name in new[] { "BG_SELECTION16", "BG_VALIDATION32" })
            {
                writer.WriteStartArray(name);
                foreach (var seed in current.RootElement.GetProperty(name).EnumerateArray())
                    writer.WriteNumberValue(seed.GetInt32());
                writer.WriteEndArray();
            }
            writer.WriteEndObject();
        }
        return Hash(canonical.ToArray()) == pin.RootElement.GetProperty("CanonicalSha256").GetString();
    }
}
