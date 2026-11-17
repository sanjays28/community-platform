// The default chart of accounts (docs/04-specs/accounting/chart-of-accounts.md, template section). Type "Fund" is `fund`.
export type AccountType = "asset" | "liability" | "fund" | "income" | "expense";
export interface ChartAccount {
  code: string;
  name: string;
  type: AccountType;
  system: boolean;
}

const a = (code: string, name: string, type: AccountType, system = false): ChartAccount => ({ code, name, type, system });

export const CHART: readonly ChartAccount[] = [
  a("1101", "Bank account: main", "asset", true), a("1150", "Cash in hand", "asset", true), a("1160", "Petty cash", "asset"),
  a("1201", "Member dues receivable", "asset", true), a("1202", "Other receivables", "asset"), a("1301", "Fixed deposits: general", "asset"),
  a("1302", "Fixed deposits: sinking fund", "asset"), a("1401", "Advances to vendors", "asset"), a("1402", "Security deposits paid", "asset"),
  a("1403", "TDS receivable", "asset"), a("1501", "Equipment", "asset"), a("1902", "Payment gateway clearing", "asset", true),
  a("2101", "Member credits and advances", "liability", true), a("2201", "Renovation and interior deposits", "liability"),
  a("2202", "Amenity booking deposits", "liability"), a("2301", "Vendor payables", "liability", true), a("2311", "TDS payable", "liability", true),
  a("2312", "GST output payable", "liability", true), a("2401", "Expenses payable", "liability"), a("2601", "Suspense: unidentified receipts", "liability", true),
  a("3101", "General fund (accumulated surplus)", "fund", true), a("3201", "Sinking fund", "fund", true), a("3301", "Repair and maintenance fund", "fund"),
  a("3401", "Corpus fund", "fund"), a("3501", "Other earmarked funds", "fund"), a("3901", "Opening balance equity", "fund", true),
  a("4101", "Maintenance charges", "income", true), a("4102", "Parking charges", "income"), a("4103", "Water charges recovered", "income"),
  a("4104", "Common electricity recovered", "income"), a("4105", "Amenity and clubhouse charges", "income"), a("4106", "Late payment charges", "income", true),
  a("4107", "Transfer, NOC and membership fees", "income"), a("4108", "Non-occupancy charges", "income"), a("4109", "Other charges to members", "income", true),
  a("4201", "Interest on savings account", "income", true), a("4202", "Interest on fixed deposits", "income"), a("4301", "Other income", "income"),
  a("4401", "Event contributions", "income"), a("5101", "Security services", "expense"), a("5102", "Housekeeping", "expense"),
  a("5103", "Gardening", "expense"), a("5104", "Lift maintenance and repairs", "expense"), a("5105", "Generator and electrical maintenance", "expense"),
  a("5106", "Plumbing, STP and water treatment", "expense"), a("5107", "Water tankers and supply", "expense"), a("5108", "Common area electricity", "expense"),
  a("5109", "Water board charges", "expense"), a("5110", "Pest control", "expense"), a("5111", "General repairs and maintenance", "expense"),
  a("5201", "Salaries and wages", "expense"), a("5301", "Bank and payment gateway charges", "expense", true), a("5302", "Software and subscriptions", "expense"),
  a("5303", "Printing and stationery", "expense"), a("5304", "Audit fees", "expense"), a("5305", "Legal and professional fees", "expense"),
  a("5306", "Insurance", "expense"), a("5307", "Property tax and statutory fees", "expense"), a("5401", "Events and festivals", "expense"),
  a("5501", "Bad debts written off", "expense"), a("5901", "Rounding difference", "expense", true),
];

export const CODES: ReadonlySet<string> = new Set(CHART.map((x) => x.code));
export const typeOf = (code: string): AccountType | undefined => CHART.find((x) => x.code === code)?.type;
