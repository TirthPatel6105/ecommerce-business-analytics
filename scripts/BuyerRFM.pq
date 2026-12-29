let
    Source = OrderAudit,
    ReferenceDate = Date.AddDays(List.Max(Source[OrderDate]),1),
    ThresholdDays = 180,
    Grouped = Table.Group(Source,{"Buyer"},{
        {"Last order", each List.Max([OrderDate]), type date},
        {"Frequency", each Table.RowCount(_), Int64.Type},
        {"Monetary", each List.Sum([Revenue]), Currency.Type},
        {"Profit", each List.Sum([Profit]), Currency.Type}
    }),
    Recency = Table.AddColumn(Grouped,"Recency",each Duration.Days(ReferenceDate-[Last order]),Int64.Type),
    Cutoff = List.Percentile(Recency[Monetary],0.80,[PercentileMode=PercentileMode.ExcelInc]),
    Labeled = Table.AddColumn(Recency,"Group",each
        if [Frequency]>=2 and [Recency]>ThresholdDays then "At risk"
        else if [Monetary]>=Cutoff and [Recency]<=ThresholdDays then "Active high value"
        else if [Frequency]>=2 then "Other repeat"
        else if [Recency]<=ThresholdDays then "Recent single"
        else "Older single",type text),
    Renamed = Table.RenameColumns(Labeled,{{"Buyer","Customer ID"}}),
    Reordered = Table.ReorderColumns(Renamed,{"Customer ID","Last order","Recency","Frequency","Monetary","Profit","Group"}),
    Result = Table.Sort(Reordered,{{"Monetary",Order.Descending},{"Customer ID",Order.Ascending}})
in
    Result
