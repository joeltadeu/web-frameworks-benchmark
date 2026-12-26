FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /app
COPY *.csproj ./
RUN dotnet restore
COPY . ./
RUN dotnet publish -c Release -o /published-app

FROM mcr.microsoft.com/dotnet/aspnet:10.0
# appsettings.json is read from the working directory
WORKDIR /app
COPY --from=build /published-app .

EXPOSE 8080
ENTRYPOINT ["dotnet", "ms-book-dotnet-entity-framework.dll"]
