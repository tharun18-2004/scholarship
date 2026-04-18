export const studentProfile = {
  studentName: "Asha Patel",
  studyLevel: "Undergraduate",
  trackedCount: 3,
  source: "All",
  field: "computer science software engineering artificial intelligence",
  country: "india south asia international",
  applicantType: "general student applicant",
  category: "OBC",
  grades: "88%",
  familyIncome: "240000",
};

export const sampleMessages = [
  {
    role: "assistant" as const,
    content:
      "Hello. I am your scholarship assistant. I can help you understand eligibility, deadlines, required documents, and next application steps from your student profile.",
  },
  {
    role: "user" as const,
    content: "What should I focus on first?",
  },
  {
    role: "assistant" as const,
    content:
      "Start with deadline-driven scholarships, then prepare your transcript, income proof, and a reusable statement of purpose draft. Your profile suggests both merit and need-based opportunities are relevant.",
  },
];

export const quickMatches = [
  {
    title: "DAAD Study Scholarships",
    fitScore: 91,
    deadline: "Check official site",
  },
  {
    title: "JN Tata Endowment",
    fitScore: 87,
    deadline: "Check official site",
  },
  {
    title: "Erasmus Mundus",
    fitScore: 84,
    deadline: "Check official site",
  },
];
