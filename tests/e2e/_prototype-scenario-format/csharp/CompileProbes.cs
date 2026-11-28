// PROBE: errors that C# catches in the editor or at build time, with no schema and no runner check.
// To see them, uncomment the next line, then look at the red underlines (Problems panel) and run `dotnet build`.
// #define COMPILE_PROBES
#if COMPILE_PROBES
static class CompileProbes
{
    static async Task Probes(Actor dana)
    {
        var groceries = await dana.HasList("Groceries");
        await dana.Delets(groceries);                 // 1. typo in a step name (YAML: broken/1-typo-in-key)
        await dana.HasList(42);                       // 2. wrong argument type (YAML: broken/2-wrong-type)
        await ghost.SeesNoLists();                    // 3. actor that does not exist (YAML: broken/3-undeclared-actor)
        await dana.Deletes(neverCreated);             // 4. list used before it exists (YAML: broken/4-list-not-created)
    }
}
#endif
