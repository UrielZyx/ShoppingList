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

// Runtime probes: each should FAIL with a readable message (the C# twins of the broken YAML files that fail at run time).
async Task WrongExpectation()
{
    var dana = new Actor(baseUrl, "Dana");
    var groceries = await dana.HasList("Groceries", "Milk");
    await dana.Sees(groceries, purchased: ["Milk"]);            // Milk was never marked purchased
}
async Task ListNeverCreated()
{
    var dana = new Actor(baseUrl, "Dana");
    await dana.Deletes(new ListRef("Groceries"));               // nobody created it
}
foreach (var (name, run) in new (string, Func<Task>)[] { ("PROBE wrong expectation", WrongExpectation), ("PROBE list never created", ListNeverCreated) })
{
    try { await run(); Console.WriteLine($"UNEXPECTED PASS  {name}"); }
    catch (Exception e) { Console.WriteLine($"expected FAIL    {name}: {e.Message}"); }
}
