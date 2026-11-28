// PROTOTYPE, UNBUILT. The two reference scenarios as plain C#.
var baseUrl = args.FirstOrDefault() ?? "http://127.0.0.1:8080";

async Task OwnerDeletesAList()
{
    var dana = new Actor(baseUrl, "Dana");
    var groceries = await dana.HasList("Groceries");
    await dana.Deletes(groceries);
    await dana.SeesNoLists();
}

async Task PartnerMarksItemsPurchased()
{
    var (dana, eli, frank) = (new Actor(baseUrl, "Dana"), new Actor(baseUrl, "Eli"), new Actor(baseUrl, "Frank"));
    var groceries = await dana.HasList("Groceries", "Milk", "Bread", "Eggs");
    await dana.Shares(groceries, with: eli);
    await eli.MarksPurchased(groceries, "Milk", "Eggs");
    await dana.Sees(groceries, unpurchased: ["Bread"], purchased: ["Milk", "Eggs"]);
    await dana.UnmarksPurchased(groceries, "Milk");
    await dana.Sees(groceries, unpurchased: ["Milk", "Bread"], purchased: ["Eggs"]);
    await eli.Sees(groceries, unpurchased: ["Milk", "Bread"], purchased: ["Eggs"]);
    await frank.SeesNoLists();
}

foreach (var (name, run) in new (string, Func<Task>)[] { ("Owner deletes a list", OwnerDeletesAList), ("Partner marks items purchased", PartnerMarksItemsPurchased) })
{
    try { await run(); Console.WriteLine($"PASS  {name}"); }
    catch (Exception e) { Console.WriteLine($"FAIL  {name}: {e.Message}"); }
}
