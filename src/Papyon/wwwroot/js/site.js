// DOM: mobil menüyü ve form alanlarını bulur, kullanıcı etkileşimine tepki verir.
const sidebar = document.getElementById("app-sidebar");
const menuButton = document.querySelector(".mobile-menu-button");
const overlay = document.querySelector(".sidebar-overlay");
if (sidebar && menuButton) {
    const mobile = window.matchMedia("(max-width:991px)");
    function closeMenu() {
        sidebar.classList.remove("open");
        overlay.classList.remove("visible");
        menuButton.setAttribute("aria-expanded", "false");
        sidebar.inert = mobile.matches;
    }
    menuButton.addEventListener("click", function () {
        if (sidebar.classList.contains("open")) { closeMenu(); return; }
        sidebar.classList.add("open");
        sidebar.inert = false;
        overlay.classList.add("visible");
        menuButton.setAttribute("aria-expanded", "true");
        sidebar.querySelector("a").focus();
    });
    overlay.addEventListener("click", closeMenu);
    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && sidebar.classList.contains("open")) { closeMenu(); menuButton.focus(); }
    });
    mobile.addEventListener("change", closeMenu);
    closeMenu();
}

// Tarayıcının diline bağlı kalmadan kısa Türkçe doğrulama mesajları gösterilir.
document.addEventListener("invalid", function (event) {
    const field = event.target;
    if (field.validity.valueMissing) field.setCustomValidity("Bu alanı doldurun.");
    else if (field.validity.typeMismatch) field.setCustomValidity("Geçerli bir e-posta adresi girin.");
    else if (field.validity.tooShort) field.setCustomValidity("Bu alana en az " + field.minLength + " karakter girin.");
    else if (field.validity.tooLong) field.setCustomValidity("Bu alana en fazla " + field.maxLength + " karakter girin.");
    else if (field.validity.patternMismatch) field.setCustomValidity(field.dataset.validationMessage || "Bilgileri istenen biçimde girin.");
    else if (field.validity.rangeUnderflow || field.validity.rangeOverflow) field.setCustomValidity("Girdiğiniz değer izin verilen aralıkta olmalı.");
    else if (field.validity.badInput) field.setCustomValidity("Geçerli bir değer girin.");
    else if (field.validity.stepMismatch) field.setCustomValidity("İzin verilen aralıkta bir değer girin.");
    else if (!field.validity.valid && !field.validity.customError) field.setCustomValidity("Bilgileri kontrol edip yeniden deneyin.");
}, true);
document.addEventListener("input", function (event) {
    if (typeof event.target.setCustomValidity === "function") event.target.setCustomValidity("");
});
document.addEventListener("change", function (event) {
    if (typeof event.target.setCustomValidity === "function") event.target.setCustomValidity("");
});
document.querySelectorAll(".input-validation-error").forEach(function (field) {
    field.setAttribute("aria-invalid", "true");
    const error = document.querySelector('[data-valmsg-for="' + field.name + '"]');
    if (error) {
        error.id = field.id + "-error";
        field.setAttribute("aria-describedby", ((field.getAttribute("aria-describedby") || "") + " " + error.id).trim());
    }
});
document.addEventListener("submit", function (event) {
    if (event.target.matches(".confirm-delete") && !window.confirm("Bu kaydı silmek istediğinize emin misiniz?")) event.preventDefault();
});

// Kart alanları yalnız bu sayfada kullanılır; name alanları olmadığı için POST'a eklenmez.
const checkoutForm = document.getElementById("checkout-form");
if (checkoutForm) {
    const number = document.getElementById("CardNumber");
    const holder = document.getElementById("CardHolder");
    const expiry = document.getElementById("CardExpiry");
    const amount = document.getElementById("Amount");
    const balance = Number(checkoutForm.dataset.balance);
    const money = new Intl.NumberFormat("tr-TR", { style: "currency", currency: "TRY" });

    number.addEventListener("input", function () {
        const digits = number.value.replace(/\D/g, "").slice(0, 16);
        number.value = digits.replace(/(.{4})/g, "$1 ").trim();
        document.getElementById("card-number-preview").textContent = number.value || "•••• •••• •••• ••••";
    });
    holder.addEventListener("input", function () {
        document.getElementById("card-name-preview").textContent = holder.value.toLocaleUpperCase("tr-TR") || "AD SOYAD";
    });
    expiry.addEventListener("input", function () {
        const digits = expiry.value.replace(/\D/g, "").slice(0, 4);
        expiry.value = digits.length > 2 ? digits.slice(0, 2) + "/" + digits.slice(2) : digits;
        document.getElementById("card-expiry-preview").textContent = expiry.value || "AA/YY";
    });
    function updateRemaining() {
        const valid = /^\d+(,\d{1,2})?$/.test(amount.value.trim());
        const value = Number(amount.value.replace(",", "."));
        document.getElementById("checkout-remaining").textContent = valid && value > 0 && value <= balance
            ? money.format(balance - value) : "Tutarı kontrol edin";
    }
    amount.addEventListener("input", updateRemaining);
    updateRemaining();
    checkoutForm.addEventListener("submit", function () {
        const button = document.getElementById("checkout-submit");
        button.disabled = true;
        button.textContent = "Ödeme işleniyor…";
    });
    // Tarayıcı geri düğmesiyle form geri yüklenirse düğme kullanılabilir kalsın.
    window.addEventListener("pageshow", function () {
        const button = document.getElementById("checkout-submit");
        button.disabled = balance <= 0;
        button.textContent = "Ödemeyi tamamla";
    });
}

// Flatpickr: tarayıcının dilinden bağımsız Türkçe ay ve gün adları gösterir.
// Görünen alan Türkçedir; asıl form alanı sunucuya yine ISO tarih/dönem gönderir.
document.querySelectorAll("[data-calendar]").forEach(function (input) {
    const monthOnly = input.dataset.calendar === "month";
    flatpickr(input, {
        locale: { ...flatpickr.l10ns.tr, yearAriaLabel: "Yıl", monthAriaLabel: "Ay" },
        disableMobile: true,
        allowInput: true,
        altInput: true,
        dateFormat: monthOnly ? "Y-m" : "Y-m-d",
        altFormat: monthOnly ? "F Y" : "d.m.Y",
        ariaDateFormat: "j F Y",
        maxDate: input.getAttribute("max") || undefined,
        plugins: monthOnly ? [new monthSelectPlugin({ dateFormat: "Y-m", altFormat: "F Y" })] : [],
        onReady: function (_dates, _text, picker) {
            const visible = picker.altInput;
            visible.id = input.id + "-display";
            visible.inputMode = "none";
            visible.autocomplete = "off";
            document.querySelectorAll("label").forEach(function (label) {
                if (label.htmlFor === input.id) label.htmlFor = visible.id;
            });
            ["aria-describedby", "aria-invalid"].forEach(function (attribute) {
                if (input.hasAttribute(attribute)) visible.setAttribute(attribute, input.getAttribute(attribute));
            });
            picker.calendarContainer.setAttribute("lang", "tr");
            picker.calendarContainer.querySelector(".flatpickr-prev-month").setAttribute("aria-label", monthOnly ? "Önceki yıl" : "Önceki ay");
            picker.calendarContainer.querySelector(".flatpickr-next-month").setAttribute("aria-label", monthOnly ? "Sonraki yıl" : "Sonraki ay");
        }
    });
});

// jQuery + AJAX: sunucudan dönen partial HTML ile yalnız aidat tablosu yenilenir.
$(function () {
    let currentRequest = null;
    let requestNumber = 0;
    $("#charge-filter").on("submit", function (event) {
        event.preventDefault();
        const $form = $(this);
        const $feedback = $("#filter-feedback");
        const number = ++requestNumber;
        if (currentRequest) currentRequest.abort();
        $("#filter-submit").prop("disabled", true);
        $("#charge-results").attr("aria-busy", "true");
        $feedback.removeClass("text-danger").text("Aidatlar yükleniyor…");
        currentRequest = $.ajax({ url: $form.attr("action"), method: "GET", data: $form.serialize(), dataType: "html" })
            .done(function (html) {
                if (number !== requestNumber) return;
                const $table = $(html).filter("table[data-count]");
                if (!$table.length) {
                    $feedback.addClass("text-danger").text("Oturumunuz sona ermiş olabilir. Sayfayı yenileyip tekrar giriş yapın.");
                    return;
                }
                $("#charge-results").html(html);
                $feedback.text($table.attr("data-count") + " kayıt listeleniyor.");
            })
            .fail(function (xhr, status) {
                if (number !== requestNumber || status === "abort") return;
                const message = xhr.status === 401
                    ? "Oturumunuz sona ermiş olabilir. Sayfayı yenileyip tekrar giriş yapın."
                    : xhr.status === 403
                        ? "Bu listeyi görüntüleme yetkiniz bulunmuyor. Sayfayı yenileyin."
                        : "Aidatlar yüklenemedi. Bağlantınızı kontrol edip yeniden deneyin.";
                $feedback.addClass("text-danger").text(message);
            })
            .always(function () {
                if (number !== requestNumber) return;
                currentRequest = null;
                $("#filter-submit").prop("disabled", false);
                $("#charge-results").attr("aria-busy", "false");
            });
    });
});
