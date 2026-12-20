using System.Globalization;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.ModelBinding;
namespace Papyon.Services;
// Para girişi tek anlamlıdır: 1250 veya 1250,50. Nokta binlik/ondalık karışıklığına yol açmaz.
public class TurkishMoneyBinder : IModelBinder
{
    public Task BindModelAsync(ModelBindingContext context)
    {
        var value = context.ValueProvider.GetValue(context.ModelName);
        context.ModelState.SetModelValue(context.ModelName, value);
        var text = value.FirstValue?.Trim() ?? "";
        if (Regex.IsMatch(text, @"^\d{1,10}(,\d{1,2})?$") &&
            decimal.TryParse(text, NumberStyles.AllowDecimalPoint, CultureInfo.GetCultureInfo("tr-TR"), out var amount))
        {
            context.Result = ModelBindingResult.Success(amount);
        }
        else
        {
            context.ModelState.TryAddModelError(context.ModelName, "Tutarı 1250,50 biçiminde, binlik ayırıcı olmadan girin.");
        }

        return Task.CompletedTask;
    }
}
