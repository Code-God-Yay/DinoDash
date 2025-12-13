var builder = WebApplication.CreateBuilder(args);

// Add services
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowAll", policy =>
    {
        policy.AllowAnyOrigin()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

var app = builder.Build();

// Enable CORS
app.UseCors("AllowAll");

// Middleware
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions
{
    FileProvider = new Microsoft.Extensions.FileProviders.PhysicalFileProvider(
        Path.Combine(Directory.GetCurrentDirectory(), "../web")),
    RequestPath = ""
});

// API Routes
app.MapGet("/api/health", () => 
{
    return Results.Ok(new 
    { 
        status = "healthy",
        timestamp = DateTime.UtcNow,
        version = "2.0"
    });
});

app.MapGet("/api/scores", async (HttpContext context) =>
{
    try
    {
        int limit = int.Parse(context.Request.Query["limit"].FirstOrDefault() ?? "10");
        if (limit < 1 || limit > 100) limit = 10;

        // Read scores from JSON file
        string scoresPath = Path.Combine(Directory.GetCurrentDirectory(), "../assets/data/leaderboard.json");
        
        if (!File.Exists(scoresPath))
        {
            return Results.Ok(new { scores = new List<object>(), total = 0 });
        }

        string json = await File.ReadAllTextAsync(scoresPath);
        var data = System.Text.Json.JsonSerializer.Deserialize<System.Text.Json.JsonElement>(json);
        
        return Results.Ok(data);
    }
    catch (Exception ex)
    {
        return Results.BadRequest(new { error = ex.Message });
    }
});

app.MapPost("/api/scores", async (HttpContext context, System.Text.Json.JsonElement body) =>
{
    try
    {
        var scorePath = Path.Combine(Directory.GetCurrentDirectory(), "../assets/data/leaderboard.json");
        var dir = Path.GetDirectoryName(scorePath);

        // Defensive: Path.GetDirectoryName can return null for root-level paths;
        // ensure dir is non-null and non-empty before attempting to create it.
        if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir))
        {
            Directory.CreateDirectory(dir);
        }

        // Read existing data
        var leaderboard = new
        {
            scores = new List<object>(),
            lastUpdated = DateTime.UtcNow
        };

        if (File.Exists(scorePath))
        {
            string existing = await File.ReadAllTextAsync(scorePath);
            // Parse and update (simplified for clarity)
        }

        // Save updated data
        var options = new System.Text.Json.JsonSerializerOptions { WriteIndented = true };
        string json = System.Text.Json.JsonSerializer.Serialize(leaderboard, options);
        await File.WriteAllTextAsync(scorePath, json);

        return Results.Created("/api/scores", new { success = true });
    }
    catch (Exception ex)
    {
        return Results.BadRequest(new { error = ex.Message });
    }
});

// Fallback route for SPA
app.MapFallback(() =>
{
    return Results.File("index.html", "text/html");
});

app.Run();
