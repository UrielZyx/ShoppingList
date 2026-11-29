// PROTOTYPE, UNBUILT. The "step vocabulary" is these methods: adding a step = adding a method. No schema, no parser.
using System.Net.Http.Json;

public record ListRef(string Name);

public class Actor
{
    private readonly HttpClient _http;
    public string Alias { get; }
    public string User { get; }
    public Actor(string baseUrl, string alias)
    {
        Alias = alias; User = $"{alias}-{Guid.NewGuid():N}"[..(alias.Length + 7)];   // fresh, unique user per scenario
        _http = new HttpClient { BaseAddress = new Uri(baseUrl) };
        _http.DefaultRequestHeaders.Add("X-Actor", User);                          // stub auth; the real driver signs in
    }
    private async Task<string> IdOf(ListRef list)
    {
        var lists = await _http.GetFromJsonAsync<List<ListDto>>("/lists") ?? [];
        return (lists.SingleOrDefault(l => l.Name == list.Name) ?? throw new Exception($"{Alias} has no list named {list.Name}")).Id;
    }
    /// <summary>The actor creates a list, optionally with items.</summary>
    public async Task<ListRef> HasList(string name, params string[] items)
    {
        var r = await _http.PostAsJsonAsync("/lists", new { name, items }); r.EnsureSuccessStatusCode(); return new ListRef(name);
    }
    /// <summary>The actor deletes a list they own.</summary>
    public async Task Deletes(ListRef list) => (await _http.DeleteAsync($"/lists/{await IdOf(list)}")).EnsureSuccessStatusCode();
    /// <summary>The owner gives another user access to a list. Beyond the walking skeleton; shown for scale.</summary>
    public async Task Shares(ListRef list, Actor with) =>
        (await _http.PostAsJsonAsync($"/lists/{await IdOf(list)}/members", new { user = with.User })).EnsureSuccessStatusCode();
    /// <summary>The actor marks items on a list as purchased.</summary>
    public async Task MarksPurchased(ListRef list, params string[] items) => await Set(list, items, true);
    /// <summary>The actor returns purchased items to unpurchased.</summary>
    public async Task UnmarksPurchased(ListRef list, params string[] items) => await Set(list, items, false);
    private async Task Set(ListRef list, string[] items, bool purchased)
    {
        var id = await IdOf(list);
        foreach (var i in items) (await _http.PutAsJsonAsync($"/lists/{id}/items/{i}", new { purchased })).EnsureSuccessStatusCode();
    }
    /// <summary>The actor sees a list with exactly these unpurchased and purchased items (order does not matter).</summary>
    public async Task Sees(ListRef list, string[]? unpurchased = null, string[]? purchased = null)
    {
        var l = await _http.GetFromJsonAsync<ListDetail>($"/lists/{await IdOf(list)}") ?? throw new Exception("no list");
        if (unpurchased is not null) Same(unpurchased, l.Items.Where(i => !i.Purchased).Select(i => i.Name), $"{Alias} unpurchased");
        if (purchased is not null) Same(purchased, l.Items.Where(i => i.Purchased).Select(i => i.Name), $"{Alias} purchased");
    }
    /// <summary>The actor's list of lists is empty.</summary>
    public async Task SeesNoLists()
    {
        var lists = await _http.GetFromJsonAsync<List<ListDto>>("/lists") ?? [];
        if (lists.Count != 0) throw new Exception($"{Alias} expected no lists, saw {lists.Count}");
    }
    private static void Same(IEnumerable<string> expected, IEnumerable<string> actual, string what)
    {
        if (!expected.Order().SequenceEqual(actual.Order())) throw new Exception($"{what}: expected [{string.Join(", ", expected)}], saw [{string.Join(", ", actual)}]");
    }
    private record ListDto(string Id, string Name);
    private record ItemDto(string Name, bool Purchased);
    private record ListDetail(string Id, string Name, List<ItemDto> Items);
}
