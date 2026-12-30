using System.Text.Json;
using Gcam.Configuration;
using Gcam.Core;
using Gcam.Simulation;
using Gcam.Tests.Harness;

namespace Gcam.Tests;

/// <summary>Independent orchestration of the point instrument. Transport, RNG and decoder primitives are shared;
/// errors inside those primitives are not seen by this oracle.</summary>
public sealed class AngularMeasurementKnownAnswerTests
{
    [Fact]
    public void PointRms_UsesBothAxesAndTheRealizationCount()
    {
        var spec = new AmbientEvidenceRequest.AngularResolutionSpec
        {
            Scenario = "samples/scenario_handheld.json", SourceDetectorMm = 1000, Window = "cs662",
            SeparationsElements = [], CountsPerSource = [], Ratios = [], Placements = [], Mlem = [],
            PointPhotons = 20_000, PointCounts = [35], PointRepeats = 7, JitterElements = 0.37
        };
        var q = new AmbientEvidenceRequest { Seed = 3401, RepoRoot = RepoPaths.Root, Family = "angres",
            Windows = [new AmbientGateRequest.WindowSpec { Name = "cs662", LowKeV = 595.53, HighKeV = 727.87 }], AngularResolution = spec };
        var result = JsonSerializer.SerializeToElement(AngularResolutionStudy.Run(q));
        var cfg = ConfigLoader.Load(RepoPaths.Sample("scenario_handheld.json"));
        cfg.Seed = q.Seed;
        cfg.Geometry.SourceMaskDistanceMm = 1000 - cfg.Geometry.MaskDetectorDistanceMm;
        cfg.Decoder = new DecoderConfig { Cyclic = false, SubCellInterpolation = SubCellMethod.Tent };
        var phase = AmbientEvidence.Stream(q.Seed, 400001);
        double element = Math.Atan(cfg.Mask.CellPitchMm / cfg.Geometry.MaskDetectorDistanceMm);
        double px = 1000 * Math.Tan((2 * phase.NextDouble() - 1) * .37 * element);
        double py = 1000 * Math.Tan((2 * phase.NextDouble() - 1) * .37 * element);
        cfg.Source.Position = [px, py, 0];
        var map = GateResponse.Source(cfg, 20_000, GateResponse.StreamSeed(q.Seed, 400100),
            [new CountingWindow("cs662", 595.53, 727.87, cfg.Detector.EnergyResolutionFwhm)]).RatePerPixel[0];
        var lambda = map.Select(v => 35 * v / map.Sum()).ToArray();
        var counts = new int[map.Length];
        var search = new CorrelationSearch(cfg);
        var recon = new double[search.GridPoints];
        var rng = AmbientEvidence.Stream(q.Seed, 400200);
        var dx = new List<double>(); var dy = new List<double>();
        for (int r = 0; r < 7; r++)
        {
            AmbientEvidence.Draw(rng, lambda, counts);
            search.Reconstruct(counts, recon);
            var p = search.DecoderEstimate(recon);
            dx.Add((Math.Atan(p.X / 1000) - Math.Atan(px / 1000)) * 180 / Math.PI);
            dy.Add((Math.Atan(p.Y / 1000) - Math.Atan(py / 1000)) * 180 / Math.PI);
        }
        Assert.NotEqual(dx.Sum(v => v * v), dy.Sum(v => v * v));
        var actual = result.GetProperty("Point").GetProperty("Poisson")[0];
        Assert.Equal(Math.Sqrt(dx.Zip(dy, (x, y) => x*x + y*y).Average()), actual.GetProperty("RmsErrorDeg").GetDouble(), 12);
        Assert.Equal(dx.Average(), actual.GetProperty("MeanDxDeg").GetDouble(), 12);
        Assert.Equal(dy.Average(), actual.GetProperty("MeanDyDeg").GetDouble(), 12);
    }

    [Fact]
    public void VerticalWidth_IsIndependentOfHorizontalWidth()
    {
        double[] image = new double[49];
        image[3 * 7 + 3] = 8;
        image[3 * 7 + 2] = image[3 * 7 + 4] = 4;
        image[2 * 7 + 3] = image[4 * 7 + 3] = 6;
        var f = ResolvedPair.Fwhm(image, new ResolvedPair.GridFrame(7, -3, 1, 100), 0);
        Assert.Equal(2 * Math.Atan(1.0 / 100) * 180 / Math.PI, f.X, 12);
        Assert.Equal(2 * Math.Atan((4.0/3) / 100) * 180 / Math.PI, f.Y, 12);
    }

    [Fact]
    public void UnequalPair_CountAllocationAndAssignmentCapMatchIndependentReplay()
    {
        var spec = new AmbientEvidenceRequest.AngularResolutionSpec
        {
            Scenario = "samples/scenario_handheld.json", SourceDetectorMm = 1000, Window = "cs662",
            SeparationsElements = [3], CountsPerSource = [20], Ratios = [.25], Placements = ["axis"],
            Valleys = [.25], Mlem = [], PointPhotons = 0, MapPhotons = 20_000, Repeats = 64, RecordStatistics = true
        };
        var q = new AmbientEvidenceRequest { Seed = 3401, RepoRoot = RepoPaths.Root, Family = "angres",
            Windows = [new AmbientGateRequest.WindowSpec { Name = "cs662", LowKeV = 595.53, HighKeV = 727.87 }], AngularResolution = spec };
        var result = JsonSerializer.SerializeToElement(AngularResolutionStudy.Run(q));
        var cfg = ConfigLoader.Load(RepoPaths.Sample("scenario_handheld.json"));
        cfg.Seed = q.Seed;
        cfg.Geometry.SourceMaskDistanceMm = 1000 - cfg.Geometry.MaskDetectorDistanceMm;
        cfg.Decoder = new DecoderConfig { Cyclic = false, SubCellInterpolation = SubCellMethod.Tent };
        var phase = AmbientEvidence.Stream(q.Seed, 400001);
        double jx = (2 * phase.NextDouble() - 1) * spec.JitterElements;
        double jy = (2 * phase.NextDouble() - 1) * spec.JitterElements;
        double e = Math.Atan(cfg.Mask.CellPitchMm / cfg.Geometry.MaskDetectorDistanceMm);
        (double X, double Y) Point(double y) => (1000 * Math.Tan(jx * e), 1000 * Math.Tan(y * e));
        var s1 = Point(jy - 1.5); var s2 = Point(jy + 1.5);
        double[] Map((double X, double Y) p, uint purpose)
        {
            var c = cfg.Clone(); c.Source.Position = [p.X, p.Y, 0];
            var a = GateResponse.Source(c, 20_000, GateResponse.StreamSeed(q.Seed, purpose),
                [new CountingWindow("cs662", 595.53, 727.87, c.Detector.EnergyResolutionFwhm)]).RatePerPixel[0];
            return a.Select(v => v / a.Sum()).ToArray();
        }
        var weak = Map(s1, 401000); var strong = Map(s2, 401001);
        // 1:4 counts: 20 + 80; centroid at 80% of the interval.
        var centre = Map(Point(jy - 1.5 + .8 * 3), 401002);
        var search = new CorrelationSearch(cfg);
        var frame = new ResolvedPair.GridFrame(search.GridSize, search.OriginMm, search.StepMm, 1000);
        var rng = AmbientEvidence.Stream(q.Seed, 420000);
        var cnt = new int[weak.Length]; var recon = new double[search.GridPoints];
        var expected = new List<float>[2] { [], [] };
        for (int kind = 0; kind < 2; kind++)
        {
            var lambda = kind == 0 ? weak.Zip(strong, (a,b) => 20*a + 80*b).ToArray() : centre.Select(v => 100*v).ToArray();
            for (int r = 0; r < 64; r++)
            {
                AmbientEvidence.Draw(rng, lambda, cnt); search.Reconstruct(cnt, recon);
                bool[] resolved = [false]; double[] prominence = [0];
                ResolvedPair.Test(recon, frame, true, s1, s2, e * 180 / Math.PI, [.25], resolved, prominence);
                expected[kind].Add((float)(resolved[0] ? prominence[0] : -prominence[0]));
            }
        }
        var cc = result.GetProperty("Conditions").EnumerateObject().Single().Value.GetProperty("Decoders").GetProperty("cc");
        Assert.Equal(expected[0], cc.GetProperty("PairStat")[0].EnumerateArray().Select(v => v.GetSingle()));
        Assert.Equal(expected[1], cc.GetProperty("NullStat")[0].EnumerateArray().Select(v => v.GetSingle()));
    }
}
