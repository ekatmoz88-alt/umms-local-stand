using Umms.ModernClient.Models;
using Xunit;

namespace Umms.ModernClient.Tests;

public sealed class UmmsDomainModelsTests
{
    [Fact]
    public void DocumentAndCaseModels_UseCleanDefaults()
    {
        var doc = new UmmsDocumentModel(1, 10, new DateOnly(2024, 1, 15), null, "PASSPORT", "4500", "123456", "770-001", "ОВД", "ВЫДАЧА", true, "Иван", null, "Иванов", "M");
        var kase = new UmmsCaseModel(1, "C-01", "100/24");

        Assert.Empty(doc.Operations);
        Assert.Empty(doc.Signals);
        Assert.Null(kase.FinishDate);
    }
}
