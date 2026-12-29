let
    Source = OrderAudit,
    // This extract requires order timestamp and then numeric ID to break ties.
    FirstByBuyer = Table.Group(Source, {"Buyer"}, {
        {"FirstOrder", each Table.Sort(_,{{"OrderStamp", Order.Ascending},{"Order", Order.Ascending}}){0}[Order], Int64.Type}
    }),
    Joined = Table.NestedJoin(Source, {"Buyer"}, FirstByBuyer, {"Buyer"}, "Origin", JoinKind.LeftOuter),
    First = Table.ExpandTableColumn(Joined, "Origin", {"FirstOrder"}),
    Flagged = Table.AddColumn(First, "First", each if [Order]=[FirstOrder] then 1 else 0, Int64.Type),
    Calendar = Table.AddColumn(Flagged, "Month start", each Date.StartOfMonth([OrderDate]), type date),
    Grouped = Table.Group(Calendar, {"Month start","Market","Segment"}, {
        {"Orders", each Table.RowCount(_), Int64.Type},
        {"Units", each List.Sum([Units]), Int64.Type},
        {"Revenue", each List.Sum([Revenue]), Currency.Type},
        {"Profit", each List.Sum([Profit]), Currency.Type},
        {"Losses", each List.Sum([Loss]), Int64.Type},
        {"Firsts", each List.Sum([First]), Int64.Type},
        {"Late", each List.Sum([Late]), Int64.Type}
    }),
    YearCode = Table.AddColumn(Grouped,"Year",each "Y" & Date.ToText([Month start],"yyyy","en-US"),type text),
    MonthCode = Table.AddColumn(YearCode,"Month",each Date.ToText([Month start],"yyyy-MM","en-US"),type text),
    PeriodCode = Table.AddColumn(MonthCode,"Period",each "M" & Date.ToText([Month start],"MM","en-US"),type text),
    Reordered = Table.ReorderColumns(PeriodCode,{"Year","Month","Market","Segment","Orders","Units","Revenue","Profit","Losses","Firsts","Late","Period","Month start"}),
    Result = Table.Sort(Reordered,{{"Month start",Order.Ascending},{"Market",Order.Ascending},{"Segment",Order.Ascending}})
in
    Result
