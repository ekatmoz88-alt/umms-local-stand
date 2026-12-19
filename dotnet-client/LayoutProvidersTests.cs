using PassportPaint.Common;
using Xunit;

namespace Umms.ModernClient.Tests;

public sealed class LayoutProvidersTests
{
    [Fact]
    public void CmToPx_And_PxToCm_RoundTrip()
    {
        var px = PixelUnitFactor.CmToPx(10.0);
        Assert.Equal(378, px);
        Assert.InRange(PixelUnitFactor.PxToCm(px), 9.99, 10.01);
    }

    [Fact]
    public void SaveAndLoadLayout_PreservesModel()
    {
        var path = Path.Combine(Path.GetTempPath(), $"layout_{Guid.NewGuid():N}.xml");
        try
        {
            UserLayoutProvider.SaveLayout(new PassportLayoutModel { Title = "Synthetic", PageNumber = 2 }, path);
            var loaded = UserLayoutProvider.LoadLayout(path);
            Assert.NotNull(loaded);
            Assert.Equal("Synthetic", loaded.Title);
            Assert.Equal(2, loaded.PageNumber);
        }
        finally { if (File.Exists(path)) File.Delete(path); }
    }
}
