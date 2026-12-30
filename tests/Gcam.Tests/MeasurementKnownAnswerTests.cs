using System.Reflection;
using Gcam.Core;
using Gcam.Simulation;
using Gcam.Tests.Harness;
using Gcam.Configuration;

namespace Gcam.Tests;

public sealed class MeasurementKnownAnswerTests
{
    [Fact]
    public void StatisticalHelpers_UseTwoSidedSampleStatistics()
    {
        Assert.ThrowsAny<Exception>(() => Stat.Within(-5, 0, 1, 4));
        Stat.Within(-3, 0, 1, 4);
        Assert.Equal(0.04, Stat.BinomialSigma(0.2, 100), 12);
        var (mean, variance) = Stat.Moments([1, 3, 8]);
        Assert.Equal(4, mean);
        Assert.Equal(13, variance);
    }

    [Fact]
    public void MixedMatching_UsesBothAxesAndConsumesEachPeakOnce()
    {
        var matches = MixedFieldStudy.MatchOneToOne([[1, 2], [2, 2], [9, 8]],
            [new FoundSource(4, 6, 9), new FoundSource(10, 2, 3)]);
        Assert.Equal(5, matches[0].ErrorMm);
        Assert.Equal(8, matches[1].ErrorMm);
        Assert.True(double.IsPositiveInfinity(matches[2].ErrorMm));
    }

    [Fact]
    public void MlemPeakWidth_HasPhysicalStepScale()
    {
        var image = new DetectorImage(9, 3);
        double[] row = [0, 0, 0, 2, 8, 4, 0, 0, 0];
        for (int x = 0; x < row.Length; x++) image[x, 1] = row[x];
        var decode = new DecodeResult(new SourceEstimate(new Vector3(), 1), image, 0, 0.3);
        double width = (double)typeof(MlemStudy).GetMethod("PeakFwhm", BindingFlags.NonPublic | BindingFlags.Static)!.Invoke(null, [decode])!;
        Assert.Equal(0.5, width, 12); // crossings 10/3 and 5; difference 5/3 times 0.3 mm
    }

    [Fact]
    public void MlemDefaultThreshold_RemainsQuarterValley()
    {
        var image = new DetectorImage(13, 13);
        for (int x = 0; x < 13; x++) image[x, 6] = 7;
        image[2, 6] = 12; image[10, 6] = 8;
        var decode = new DecodeResult(new SourceEstimate(new Vector3(), 1), image, -6, 1);
        double valley = (double)typeof(MlemStudy).GetMethod("ValleyDepth", BindingFlags.NonPublic | BindingFlags.Static)!.Invoke(null, [decode, 8.0])!;
        Assert.Equal(0.3, valley, 12); // mean peak 10, dip 7
        var parameter = typeof(MlemStudy).GetMethod("Run")!.GetParameters().Single(p => p.Name == "resolveThreshold");
        Assert.Equal(0.25, parameter.DefaultValue);
        Assert.True(valley > (double)parameter.DefaultValue!);
    }

    [Fact]
    public void DoseCorrection_UsesMillifractionFloorOnBothSides()
    {
        var rows = DoseStudy.OverRange(1, 1_000_000, [3600 * Math.Log(500), 3600 * Math.Log(2000)], calibrationRatio: 0.8);
        Assert.Equal(0.002, rows[0].LiveFraction, 12);
        Assert.Equal(0.8, rows[0].LiveCorrectedRatio, 12);
        Assert.Equal(0.0005, rows[1].LiveFraction, 12);
        Assert.Equal(0.4, rows[1].LiveCorrectedRatio, 12);
    }

    [Fact]
    public void DefectErrorSquared_UsesBothUnequalAxes()
    {
        double squared = (double)typeof(DetectorDefectStudy).GetMethod("Err2", BindingFlags.NonPublic | BindingFlags.Static)!
            .Invoke(null, [new FixedDecoder(), new DetectorImage(2, 3), 1.0, 2.0])!;
        Assert.Equal(25, squared); // (4-1)^2 + (6-2)^2
    }

    private sealed class FixedDecoder : IDecoder
    {
        public DecodeResult Decode(DetectorImage image) => new(new SourceEstimate(new Vector3(4, 6, 0), 1), image, 0, 1);
    }

    [Fact]
    public void Alignment_ReportsSignedBiasAndEuclideanNorm()
    {
        var rows = new AlignmentStudy(new FixedFactory()).Run(new SimulationConfig { PhotonCount = 1 },
            (1, 2, 100), [0], [], [], 10, 3);
        Assert.Single(rows);
        Assert.Equal(3, rows[0].BiasXMm);
        Assert.Equal(4, rows[0].BiasYMm);
        Assert.Equal(5, rows[0].BiasMm);
        Assert.Equal(5, rows[0].RmsMm);
    }

    private sealed class FixedFactory : ISimulationFactory, ISource, IMask, IDetector
    {
        public IRandom CreateRandom(SimulationConfig c) => new DefaultRandom(11);
        public ISource CreateSource(SimulationConfig c) => this;
        public IMask CreateMask(SimulationConfig c) => this;
        public IDetector CreateDetector(SimulationConfig c) => this;
        public IDecoder CreateDecoder(SimulationConfig c) => new FixedDecoder();
        public IEnumerable<Photon> Emit(IRandom rng, long count) => [new Photon()];
        public bool Transmit(Ray r, double e, IRandom rng) => true;
        public bool Score(Photon photon) => true;
        public DetectorImage Readout() { var img = new DetectorImage(2, 3); img[0, 0] = 1; return img; }
        public void Reset() { }
    }
}
