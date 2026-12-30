using System.Globalization;
using Gcam.Simulation;

namespace Gcam.Tests;

public sealed class NoiseStudyTests
{
    [Theory]
    [InlineData(0.9996)]
    [InlineData(1.0004)]
    public void ToCsv_PreservesRmsAcrossTheSubMillimetreBoundary(double rms)
    {
        var result = new NoiseResult { Efficiency = 0.25, Points = [new NoisePoint(100, rms, 0.4, 0.1)] };
        string csv = NoiseStudy.ToCsv("centered", result, 100, 1);
        double saved = double.Parse(csv.Split('\n')[1].Split(',')[2], CultureInfo.InvariantCulture);
        Assert.Equal(rms, saved);
    }
}
