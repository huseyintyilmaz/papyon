FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /source
COPY global.json ./
COPY src/Papyon/Papyon.csproj src/Papyon/packages.lock.json src/Papyon/
RUN dotnet restore src/Papyon/Papyon.csproj --locked-mode
COPY src/Papyon/ src/Papyon/
RUN dotnet publish src/Papyon/Papyon.csproj -c Release --no-restore -o /app/publish /p:UseAppHost=false

FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS runtime
WORKDIR /app
ENV ASPNETCORE_HTTP_PORTS=8080 \
    HOME=/home/app \
    TZ=Europe/Istanbul
RUN mkdir -p /home/app/.aspnet/DataProtection-Keys \
    && chown -R app:app /home/app/.aspnet
COPY --from=build --chown=app:app /app/publish ./
USER $APP_UID
EXPOSE 8080
ENTRYPOINT ["dotnet", "Papyon.dll"]
