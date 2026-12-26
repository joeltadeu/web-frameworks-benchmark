using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using ms_book_dotnet_entity_framework.Entities;

namespace ms_book_dotnet_entity_framework.Controllers;

[ApiController]
[Route("v1/books")]
public class BookController(DBContext context) : ControllerBase
{
    private static readonly Func<DBContext, int, Task<Book?>> ById =
        EF.CompileAsyncQuery((DBContext db, int id) => db.Books.FirstOrDefault(b => b.Id == id));

    private static readonly Func<DBContext, int, int, IAsyncEnumerable<Book>> Page =
        EF.CompileAsyncQuery((DBContext db, int after, int limit) =>
            db.Books.Where(b => b.Id > after).OrderBy(b => b.Id).Take(limit));

    // IAsyncEnumerable is written row by row, so the table is never held in memory
    [HttpGet]
    public IAsyncEnumerable<Book> Find(int? limit, int after = 0) =>
        limit is null ? context.Books.AsAsyncEnumerable() : Page(context, after, Math.Clamp(limit.Value, 1, 1000));

    [HttpGet("{id:int}")]
    public async Task<ActionResult<Book>> FindById(int id) =>
        await ById(context, id) is { } book ? book : NotFound();
}
