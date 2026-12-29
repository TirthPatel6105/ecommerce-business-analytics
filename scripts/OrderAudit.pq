let
    Source = CompletedLines,
    Grouped = Table.Group(Source,{"Order"},{
        {"Buyer", each List.Single(List.Distinct([Customer])),Int64.Type},
        {"OrderStamp",each List.Single(List.Distinct([Date])),type datetime},
        {"Late",each List.Single(List.Distinct([Late])),Int64.Type},
        {"OrderDate",each Date.From(List.Single(List.Distinct([Date]))),type date},
        {"Market",each List.Single(List.Distinct([Market])),type text},
        {"Region",each List.Single(List.Distinct([Region])),type text},
        {"Segment",each List.Single(List.Distinct([Segment])),type text},
        {"Lines",each Table.RowCount(_),Int64.Type},
        {"Units",each List.Sum([Units]),Int64.Type},
        {"Revenue",each List.Sum([Revenue]),Currency.Type},
        {"Profit",each List.Sum([Profit]),Currency.Type},
        {"Discount",each List.Sum([Discount]),Currency.Type},
        {"Gross",each List.Sum([Gross]),Currency.Type}}),
    Margin = Table.AddColumn(Grouped,"Margin",each if [Revenue]=0 then null else [Profit]/[Revenue],Percentage.Type),
    Rate = Table.AddColumn(Margin,"Effective",each if [Gross]=0 then null else [Discount]/[Gross],Percentage.Type),
    Loss = Table.AddColumn(Rate,"Loss",each if [Profit]<0 then 1 else 0,Int64.Type)
in
    Loss
