let
    // Set this to the full path of the downloaded DataCo v5 transaction file.
    FilePath = "DataCoSupplyChainDataset.csv",
    Csv = Csv.Document(File.Contents(FilePath), [Delimiter=",", Encoding=1252, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Csv, [PromoteAllScalars=true]),
    Mapping = {{"Order Item Id","Line"},{"Order Id","Order"},{"Customer Id","Customer"},{"order date (DateOrders)","Date"},{"shipping date (DateOrders)","Ship"},{"Order Region","Region"},{"Customer Segment","Segment"},{"Department Name","Department"},{"Category Name","Category"},{"Product Card Id","Product"},{"Product Name","Name"},{"Order Item Product Price","Price"},{"Order Item Quantity","Units"},{"Sales","Gross"},{"Order Item Discount","Discount"},{"Order Item Discount Rate","Rate"},{"Order Item Total","Revenue"},{"Order Profit Per Order","Profit"},{"Order Status","Status"},{"Delivery Status","Delivery"},{"Late_delivery_risk","Late"},{"Shipping Mode","Mode"}},
    Keep = Table.SelectColumns(Headers,List.Transform(Mapping, each _{0}) & {"Market"}),
    Rename = Table.RenameColumns(Keep,Mapping),
    TextCols = {"Market","Region","Segment","Department","Category","Name","Status","Delivery","Mode"},
    Clean = Table.TransformColumns(Rename,List.Transform(TextCols,each {_, Text.Trim, type text})),
    Completed = Table.SelectRows(Clean,each [Status]="COMPLETE"),
    Typed = Table.TransformColumnTypes(Completed,{{"Date",type datetime},{"Ship",type datetime},{"Line",Int64.Type},{"Order",Int64.Type},{"Product",Int64.Type},{"Customer",Int64.Type},{"Units",Int64.Type},{"Late",Int64.Type}},"en-US"),
    Amounts = Table.TransformColumns(Typed,List.Transform({"Gross","Price","Discount","Revenue","Profit","Rate"},(k)=>{k,each Number.Round(Number.FromText(_,"en-US"),2), Currency.Type})),
    Guard = Table.AddColumn(Amounts,"Verified",each if List.NonNullCount({[Line],[Order],[Customer],[Product],[Date],[Ship],[Revenue],[Profit],[Units],[Rate]})<10 or [Ship]<[Date] or [Units]<=0 or [Revenue]<=0 or [Rate]<0 or [Rate]>1 then error "Inspect the line before loading" else true,type logical),
    Verified = Table.RemoveColumns(Table.SelectRows(Guard,each [Verified]),{"Verified"}),
    Band = Table.AddColumn(Verified,"Band",each if [Rate]=0 then "Zero" else if [Rate]<0.05 then "1-4%" else if [Rate]<0.1 then "5-9%" else if [Rate]<0.15 then "10-14%" else if [Rate]<0.2 then "15-19%" else "20%+",type text),
    Month = Table.AddColumn(Band,"Month",each Date.ToText(Date.From([Date]),"yyyy-MM","en-US"),type text),
    Year = Table.AddColumn(Month,"Year",each Date.Year([Date]), Int64.Type),
    LossLine = Table.AddColumn(Year,"LossLine",each if [Profit]<0 then 1 else 0,Int64.Type),
    Sorted = Table.Sort(LossLine,{{"Date", Order.Ascending},{"Order", Order.Ascending},{"Line", Order.Ascending}}),
    Result = if Table.RowCount(Sorted)<>List.Count(List.Distinct(Sorted[Line])) then error "Duplicate line ID" else Sorted
in
    Result
