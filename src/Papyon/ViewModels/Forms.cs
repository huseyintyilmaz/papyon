using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Mvc;
using Papyon.Services;
namespace Papyon.ViewModels;

public class LoginForm
{
    [Required(ErrorMessage = "E-posta gereklidir."), EmailAddress(ErrorMessage = "Geçerli bir e-posta girin."), StringLength(200, ErrorMessage = "E-posta en fazla 200 karakter olabilir.")]
    [Display(Name = "E-posta")] public string Email { get; set; } = "";
    [Required(ErrorMessage = "Parola gereklidir."), DataType(DataType.Password)]
    [Display(Name = "Parola")] public string Password { get; set; } = "";
    public string? ReturnUrl
    {
        get; set;
    }
}
public class RegisterForm
{
    [Required(ErrorMessage = "Ad soyad gereklidir."), StringLength(120, MinimumLength = 2, ErrorMessage = "Ad soyad 2-120 karakter olmalı."), Display(Name = "Ad soyad")]
    public string FullName { get; set; } = "";
    [Required(ErrorMessage = "E-posta gereklidir."), EmailAddress(ErrorMessage = "Geçerli bir e-posta girin."), StringLength(200, ErrorMessage = "E-posta en fazla 200 karakter olabilir."), Display(Name = "E-posta")]
    public string Email { get; set; } = "";
    [Required(ErrorMessage = "Parola gereklidir."), StringLength(100, MinimumLength = 10, ErrorMessage = "Parola 10-100 karakter olmalı."), DataType(DataType.Password)]
    [RegularExpression(@"^(?=.*[A-Za-z])(?=.*\d).+$", ErrorMessage = "Parolanız harf ve rakam içermeli.")]
    [Display(Name = "Parola (en az 10 karakter)")] public string Password { get; set; } = "";
    [Required(ErrorMessage = "Parola tekrarı gereklidir."), Compare(nameof(Password), ErrorMessage = "Parolalar aynı olmalı."), DataType(DataType.Password)]
    [Display(Name = "Parola tekrarı")] public string ConfirmPassword { get; set; } = "";
}
public class ApartmentForm
{
    public int Id
    {
        get; set;
    }
    [Required(ErrorMessage = "Daire no gereklidir."), StringLength(20, ErrorMessage = "Daire no en fazla 20 karakter olabilir."), Display(Name = "Daire no")] public string Number { get; set; } = "";
    [Range(-5, 100, ErrorMessage = "Kat -5 ile 100 arasında olmalı."), Display(Name = "Kat")]
    public int Floor
    {
        get; set;
    }
    [Required(ErrorMessage = "Mülk sahibi gereklidir."), StringLength(120, ErrorMessage = "Mülk sahibi en fazla 120 karakter olabilir."), Display(Name = "Mülk sahibi")] public string OwnerName { get; set; } = "";
}
public class ResidentForm
{
    public int Id
    {
        get; set;
    }
    [Required(ErrorMessage = "Ad soyad gereklidir."), Display(Name = "Ad soyad")]
    public string FullName { get; set; } = "";
    [Display(Name = "Daire")]
    public int? ApartmentId
    {
        get; set;
    }
}
public class ChargeForm
{
    public int Id
    {
        get; set;
    }
    [Range(1, int.MaxValue, ErrorMessage = "Daire seçin."), Display(Name = "Daire")]
    public int ApartmentId
    {
        get; set;
    }
    [Required(ErrorMessage = "Dönem gereklidir."), RegularExpression(@"^\d{4}-(0[1-9]|1[0-2])$", ErrorMessage = "Dönemi yıl-ay biçiminde girin. Örnek: 2026-12.")]
    [Display(Name = "Dönem")] public string Period { get; set; } = DateTime.Today.ToString("yyyy-MM");
    [Range(typeof(decimal), "0.01", "9999999999.99", ParseLimitsInInvariantCulture = true, ErrorMessage = "Tutar 0,01 ile 9999999999,99 arasında olmalı."), Display(Name = "Tutar (₺)")]
    [ModelBinder(BinderType = typeof(TurkishMoneyBinder))]
    public decimal Amount
    {
        get; set;
    }
    [Required(ErrorMessage = "Son ödeme tarihi gereklidir."), DataType(DataType.Date), Display(Name = "Son ödeme tarihi")]
    public DateOnly DueDate { get; set; } = DateOnly.FromDateTime(DateTime.Today.AddDays(10));
    [Required(ErrorMessage = "Açıklama gereklidir."), StringLength(250, ErrorMessage = "Açıklama en fazla 250 karakter olabilir."), Display(Name = "Açıklama")] public string Description { get; set; } = "Aylık apartman aidatı";
}
public class PaymentForm
{
    public int ChargeId
    {
        get; set;
    }
    [Range(typeof(decimal), "0.01", "9999999999.99", ParseLimitsInInvariantCulture = true, ErrorMessage = "Tutar 0,01 ile 9999999999,99 arasında olmalı."), Display(Name = "Ödenen tutar (₺)")]
    [ModelBinder(BinderType = typeof(TurkishMoneyBinder))]
    public decimal Amount
    {
        get; set;
    }
    [Required(ErrorMessage = "Ödeme tarihi gereklidir."), DataType(DataType.Date), Display(Name = "Ödeme tarihi")]
    public DateOnly PaidOn { get; set; } = DateOnly.FromDateTime(DateTime.Today);
    [StringLength(250, ErrorMessage = "Not en fazla 250 karakter olabilir."), Display(Name = "Not")]
    public string? Note
    {
        get; set;
    }
    public Guid RequestId { get; set; } = Guid.NewGuid();
}
// Ödevdeki kart ekranı için yalnız borç ve tutar sunucuya gönderilir.
// Kart numarası, son kullanma ve CVV bu modele/DB'ye alınmaz.
public class CheckoutForm
{
    public int ChargeId { get; set; }

    [Range(typeof(decimal), "0.01", "9999999999.99", ParseLimitsInInvariantCulture = true,
        ErrorMessage = "Ödeme tutarı sıfırdan büyük olmalı."), Display(Name = "Ödenecek tutar (₺)")]
    [ModelBinder(BinderType = typeof(TurkishMoneyBinder))]
    public decimal Amount { get; set; }

    public Guid RequestId { get; set; }
}

public class AnnouncementForm
{
    public int Id
    {
        get; set;
    }
    [Required(ErrorMessage = "Başlık gereklidir."), StringLength(150, ErrorMessage = "Başlık en fazla 150 karakter olabilir."), Display(Name = "Başlık")] public string Title { get; set; } = "";
    [Required(ErrorMessage = "Duyuru metni gereklidir."), StringLength(4000, ErrorMessage = "Duyuru metni en fazla 4000 karakter olabilir."), Display(Name = "Duyuru metni")] public string Body { get; set; } = "";
}
