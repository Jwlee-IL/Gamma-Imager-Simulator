using System.Linq;
using Gcam.Configuration;
using Gcam.Simulation;
using Xunit;

namespace Gcam.Tests;

/// <summary>
/// Depth-of-interaction (DOI) parallax as reconstruction sees it. A gamma enters the crystal front face but interacts
/// at a random depth; for an OBLIQUE (off-axis) ray the scintillation centroid is displaced by depth·tan(angle) from
/// the front-face crossing the decoder back-projects. So DOI adds a systematic off-axis localization shift that grows
/// with crystal thickness — zero on-axis — which the centre-back-projecting decoder cannot correct.
/// </summary>
public class DoiParallaxTests
{
    [Fact]
    public void DoiAddsAnOffAxisShiftThatGrowsWithThickness_ZeroOnAxis()
    {
        var cfg = new SimulationConfig { Seed = 55 };
        var rows = new DoiParallaxStudy().Run(cfg, [0.0, 9.0], [5.0, 30.0], photonCount: 2_000_000, seed: 55);
        double Shift(double x, double t) => rows.Single(r => r.SourceXMm == x && r.CrystalThicknessMm == t).DoiShiftMm;

        // On-axis (normal incidence) there is no DOI displacement, at any thickness.
        Assert.True(System.Math.Abs(Shift(0.0, 5.0)) < 0.05, $"on-axis thin shift {Shift(0.0, 5.0):F3}");
        Assert.True(System.Math.Abs(Shift(0.0, 30.0)) < 0.05, $"on-axis thick shift {Shift(0.0, 30.0):F3}");

        // Off-axis the DOI shift is real and GROWS with crystal thickness (deeper interactions → bigger parallax).
        double thin = Shift(9.0, 5.0), thick = Shift(9.0, 30.0);
        Assert.True(thick > 1.5 * thin, $"DOI shift should grow with thickness: 5mm {thin:F3} vs 30mm {thick:F3}");
        // Sub-mm but non-negligible against the sub-cell precision floor.
        Assert.InRange(thick, 0.1, 1.0);
    }

    [Fact]
    public void TryPixel_DropsPointsOutsideEitherEdge_AndKeepsTheEdgePixels()
    {
        // 12 × 8 array of 1 mm pixels (asymmetric on purpose): half-widths 6 and 4 mm.
        const double halfW = 6.0, halfH = 4.0, pitch = 1.0;
        const int W = 12, H = 8;
        // Just outside the negative edges: truncation toward zero would map −0.3 / pitch to pixel 0.
        Assert.False(DoiParallaxStudy.TryPixel(-6.3, 0.0, halfW, halfH, pitch, W, H, out _, out _));
        Assert.False(DoiParallaxStudy.TryPixel(0.0, -4.3, halfW, halfH, pitch, W, H, out _, out _));
        // Just outside the positive edges.
        Assert.False(DoiParallaxStudy.TryPixel(6.3, 0.0, halfW, halfH, pitch, W, H, out _, out _));
        Assert.False(DoiParallaxStudy.TryPixel(0.0, 4.3, halfW, halfH, pitch, W, H, out _, out _));
        // Just inside each corner lands in that corner's pixel.
        Assert.True(DoiParallaxStudy.TryPixel(-5.7, -3.7, halfW, halfH, pitch, W, H, out int ix0, out int iy0));
        Assert.Equal((0, 0), (ix0, iy0));
        Assert.True(DoiParallaxStudy.TryPixel(5.7, 3.7, halfW, halfH, pitch, W, H, out int ix1, out int iy1));
        Assert.Equal((W - 1, H - 1), (ix1, iy1));
    }
}
