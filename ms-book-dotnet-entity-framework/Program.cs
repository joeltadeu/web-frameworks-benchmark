using Microsoft.EntityFrameworkCore;
using ms_book_dotnet_entity_framework.Entities;

var builder = WebApplication.CreateBuilder(args);

// Query logging costs more than the query itself under load
builder.Logging.SetMinimumLevel(LogLevel.Warning);

builder.Services.AddDbContextPool<DBContext>(options => options
    // Pomelo, because the connection pool of the MySQL provider from Oracle blocks threads and stalls under load
    .UseMySql(builder.Configuration.GetConnectionString("DefaultConnection")!, new MySqlServerVersion("8.4.0"))
    .UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking));

builder.Services.AddControllers();

var app = builder.Build();
app.MapControllers();
app.Run();
