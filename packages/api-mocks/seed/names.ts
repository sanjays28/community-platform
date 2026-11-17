// Committed name lists for the demo societies: common given names from several Indian languages and common family names.
// A full name is "<given> <family>". Many pairs coincide with a real person, which is harmless for private people because every
// other identifying value (phone, email, address, bank and tax ids) is impossible to be real (see fiction.ts and
// tools/ci/check_fixtures_fiction.py). Pairs that are the names of well-known public figures are refused (DENIED_NAMES), because
// a famous name in a demo can mislead. The deny list is best effort and cannot be complete; it is written to fiction-allowlist.json
// with the lists, and the CI scan fails if a person has a denied name.
export type Language = "kn" | "ta" | "te" | "hi" | "en";

export const GIVEN_NAMES: Record<Language, readonly string[]> = {
  kn: ["Ananya", "Chaitra", "Deepak", "Girish", "Harish", "Kavya", "Manjunath", "Nandini", "Prakash", "Rajesh", "Shruthi", "Suresh", "Vinay", "Sowmya", "Mahesh", "Spandana", "Naveen", "Pooja"],
  ta: ["Anbu", "Bharathi", "Chitra", "Deepa", "Ezhil", "Gokul", "Hema", "Janani", "Karthik", "Meena", "Nithya", "Priya", "Saravanan", "Thenmozhi", "Arun", "Revathi", "Murali", "Kalyani"],
  te: ["Aditya", "Bhavani", "Charan", "Divya", "Gayathri", "Harini", "Kiran", "Madhavi", "Padma", "Ramesh", "Sravani", "Venkat", "Lavanya", "Srinivas", "Swathi", "Pavan", "Anusha", "Sai"],
  hi: ["Aarav", "Anjali", "Deepika", "Gaurav", "Isha", "Kunal", "Manisha", "Neha", "Rohit", "Sanjay", "Tanvi", "Vikram", "Pallavi", "Ashok", "Ritu", "Sunil", "Komal", "Nikhil"],
  en: ["Anil", "Biju", "Devika", "Joseph", "Sneha", "Soumya", "Subhash", "Rahul", "Mary", "Thomas", "Reshma", "Abhishek", "Meera", "Prasanth", "Sheela", "Varun", "Tara", "Rohan"],
};

export const FAMILY_NAMES: readonly string[] = [
  "Rao", "Nair", "Iyer", "Reddy", "Naidu", "Shetty", "Hegde", "Gowda", "Bhat", "Kamath", "Pai", "Kulkarni", "Deshpande", "Joshi",
  "Sharma", "Verma", "Gupta", "Mehta", "Shah", "Desai", "Menon", "Pillai", "Krishnan", "Subramanian", "Raman", "Chandra", "Murthy",
  "Prasad", "Acharya", "Banerjee", "Chatterjee", "Das", "Ghosh", "Mukherjee", "Sen", "Bose", "Thomas", "Mathew", "Varghese",
  "Kurup", "Warrier", "Patil", "Pawar", "Jadhav", "Naik", "Salian", "Poojary", "Kini",
];

export const GROUPS: ReadonlyArray<{ language: Language; weight: number }> = [
  { language: "kn", weight: 35 },
  { language: "ta", weight: 15 },
  { language: "te", weight: 15 },
  { language: "hi", weight: 15 },
  { language: "en", weight: 20 },
];

export const ALL_GIVEN_NAMES: readonly string[] = Object.values(GIVEN_NAMES).flat();

/** Full names of well-known public figures that the lists can form. The generator never gives them to a person. */
export const DENIED_NAMES: ReadonlySet<string> = new Set([
  "Rohit Sharma", "Rohit Shetty", "Sunil Shetty", "Kiran Rao", "Harish Rao", "Rahul Bose", "Mahesh Bhat", "Deepa Mehta",
  "Sanjay Gupta", "Sanjay Shetty", "Kunal Shah", "Nikhil Kamath", "Varun Sharma", "Rajesh Sharma", "Naveen Rao", "Anil Sharma",
  "Ashok Mehta", "Rahul Sharma", "Tara Sharma", "Neha Sharma", "Gaurav Gupta", "Tanvi Shah", "Neha Shetty", "Rajesh Pillai", "Vinay Sharma", "Subhash Bose", "Pooja Hegde", "Mahesh Sharma",
]);
