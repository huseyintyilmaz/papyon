pm.test("Login ekranı HTTP 200 döner", function () {
  pm.response.to.have.status(200);
});
pm.test("HTML ekranı döner", function () {
  pm.expect(pm.response.headers.get("Content-Type")).to.include("text/html");
});
pm.test("Login formu CSRF alanı taşır", function () {
  pm.expect(pm.response.text()).to.include('__RequestVerificationToken');
});
