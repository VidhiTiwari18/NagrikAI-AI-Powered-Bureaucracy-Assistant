
import { useEffect, useMemo, useState } from "react";

import {
  LayoutDashboard,
  FileText,
  FolderOpen,
  Bot,
  ClipboardCheck,
  Settings,
  Search,
  Bell,
  ChevronDown,
  ArrowUpRight,
  Plus,
  Clock3,
  CheckCircle2,
  AlertCircle,
  Upload,
  Menu,
  Landmark,
  Sparkles,
  ArrowRight,
  CircleHelp,
  RefreshCw,
  Pencil,
  Trash2,
  X,
  Save,
  Send,
  ExternalLink,
  BookOpen,
  ShieldCheck,
} from "lucide-react";

import {
  getApplications,
  getDocuments,
  createApplication,
  updateApplication,
  deleteApplication,
  uploadDocument,
  updateDocument,
  deleteDocument,
  askPassportQuestion,
} from "./services/api";

// --------------------------------------------------
// NAVIGATION
// --------------------------------------------------

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "My Applications", icon: FileText },
  { label: "Documents", icon: FolderOpen },
  { label: "AI Assistant", icon: Bot },
  { label: "Document Checklist", icon: ClipboardCheck },
];

const APPLICATION_STATUSES = [
  "draft",
  "submitted",
  "pending",
  "in_progress",
  "completed",
  "approved",
  "rejected",
];

const emptyForm = {
  applicant_name: "",
  date_of_birth: "",
  service_type: "fresh",
  processing_type: "normal",
  citizenship_basis: "birth",
};

const suggestedQuestions = [
  "Which documents are accepted as proof of present address?",
  "Is Aadhaar accepted as address proof for a passport?",
  "What documents can be used as proof of date of birth?",
];

// --------------------------------------------------
// HELPER FUNCTIONS
// --------------------------------------------------

function formatDate(dateString) {
  if (!dateString) return "Date unavailable";

  const date = new Date(dateString);

  if (Number.isNaN(date.getTime())) {
    return "Date unavailable";
  }

  return date.toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function getApplicationTitle(serviceType) {
  if (serviceType === "fresh") return "Fresh Passport Application";
  if (serviceType === "reissue") return "Passport Reissue";

  return serviceType
    ? serviceType.charAt(0).toUpperCase() + serviceType.slice(1)
    : "Government Service Application";
}

function getStatusLabel(status) {
  const labels = {
    draft: "Draft",
    submitted: "Submitted",
    pending: "Pending",
    in_progress: "In progress",
    completed: "Completed",
    approved: "Approved",
    rejected: "Rejected",
  };

  return labels[status?.toLowerCase()] || status || "Unknown";
}

function getStatusClasses(status) {
  const value = status?.toLowerCase();

  if (["completed", "approved"].includes(value)) {
    return "bg-[#E6EFE6] text-[#39735B]";
  }

  if (value === "rejected") {
    return "bg-red-50 text-red-700";
  }

  if (["submitted", "pending", "in_progress"].includes(value)) {
    return "bg-[#F4EBD8] text-[#96783F]";
  }

  return "bg-[#EAF0E9] text-[#39735B]";
}

function getMaximumDateOfBirth() {
  const date = new Date();
  date.setFullYear(date.getFullYear() - 18);
  return date.toISOString().split("T")[0];
}

// --------------------------------------------------
// MAIN APPLICATION
// --------------------------------------------------

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [applications, setApplications] = useState([]);
  const [documents, setDocuments] = useState([]);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Application management
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingApplication, setEditingApplication] = useState(null);
  const [formData, setFormData] = useState(emptyForm);
  const [formError, setFormError] = useState("");

  // Document management
  const [documentSearch, setDocumentSearch] = useState("");
  const [documentBusy, setDocumentBusy] = useState(false);
  const [documentError, setDocumentError] = useState("");

  const [documentModalOpen, setDocumentModalOpen] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState(null);

  const [documentTypeDraft, setDocumentTypeDraft] = useState("");
  const [documentFieldsDraft, setDocumentFieldsDraft] = useState("{}");
  const [documentDraftError, setDocumentDraftError] = useState("");

  // AI Assistant
  const [assistantQuestion, setAssistantQuestion] = useState("");
  const [assistantMessages, setAssistantMessages] = useState([]);
  const [assistantLoading, setAssistantLoading] = useState(false);
  const [assistantError, setAssistantError] = useState("");

  // --------------------------------------------------
  // LOAD DASHBOARD DATA
  // --------------------------------------------------

  async function loadDashboardData() {
    try {
      setLoading(true);
      setError("");

      const [applicationData, documentData] = await Promise.all([
        getApplications(),
        getDocuments(),
      ]);

      setApplications(
        Array.isArray(applicationData) ? applicationData : []
      );

      setDocuments(
        Array.isArray(documentData) ? documentData : []
      );
    } catch (err) {
      console.error("Dashboard loading error:", err);
      setError(err.message || "Unable to load dashboard information.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboardData();
  }, []);

  function showSuccess(message) {
    setSuccess(message);
    setError("");
  }

  function changePage(page) {
    setActivePage(page);
    setMobileMenuOpen(false);
    setError("");
    setSuccess("");
    setDocumentError("");
    setAssistantError("");
  }

  // --------------------------------------------------
  // APPLICATION MANAGEMENT
  // --------------------------------------------------

  function openCreateModal() {
    setEditingApplication(null);
    setFormData(emptyForm);
    setFormError("");
    setModalOpen(true);
  }

  function openEditModal(application) {
    setEditingApplication(application);

    setFormData({
      applicant_name: application.applicant_name || "",
      date_of_birth: application.date_of_birth || "",
      service_type: application.service_type || "fresh",
      processing_type: application.processing_type || "normal",
      citizenship_basis: application.citizenship_basis || "birth",
    });

    setFormError("");
    setModalOpen(true);
  }

  function closeModal() {
    if (saving) return;

    setModalOpen(false);
    setEditingApplication(null);
    setFormData(emptyForm);
    setFormError("");
  }

  function handleFormChange(event) {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleApplicationSubmit(event) {
    event.preventDefault();
    setFormError("");

    const applicantName = formData.applicant_name.trim();

    if (applicantName.length < 2) {
      setFormError("Applicant name must contain at least 2 characters.");
      return;
    }

    if (!formData.date_of_birth) {
      setFormError("Please enter the date of birth.");
      return;
    }

    const dob = new Date(`${formData.date_of_birth}T00:00:00`);
    const today = new Date();

    const minimumDate = new Date(
      `${getMaximumDateOfBirth()}T00:00:00`
    );

    if (
      Number.isNaN(dob.getTime()) ||
      dob >= today ||
      dob > minimumDate
    ) {
      setFormError("Applicant must be at least 18 years old.");
      return;
    }

    const payload = {
      applicant_name: applicantName,
      date_of_birth: formData.date_of_birth,
      service_type: formData.service_type,
      processing_type: formData.processing_type,
      citizenship_basis: formData.citizenship_basis,
    };

    try {
      setSaving(true);

      if (editingApplication) {
        await updateApplication(editingApplication.id, payload);
        showSuccess("Application updated successfully.");
      } else {
        await createApplication(payload);
        showSuccess("New application created successfully.");
      }

      setModalOpen(false);
      setEditingApplication(null);
      setFormData(emptyForm);

      await loadDashboardData();
    } catch (err) {
      console.error("Application save error:", err);
      setFormError(err.message || "Unable to save application.");
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(application, newStatus) {
    if (!newStatus || newStatus === application.application_status) {
      return;
    }

    try {
      setError("");
      setSuccess("");

      await updateApplication(application.id, {
        application_status: newStatus,
      });

      showSuccess(
        `Application #${application.id} status updated successfully.`
      );

      await loadDashboardData();
    } catch (err) {
      console.error("Status update error:", err);
      setError(err.message || "Unable to update application status.");
    }
  }

  async function handleDeleteApplication(application) {
    const confirmed = window.confirm(
      `Are you sure you want to delete application #${application.id} belonging to ${application.applicant_name}? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setError("");
      setSuccess("");

      await deleteApplication(application.id);

      showSuccess(
        `Application #${application.id} deleted successfully.`
      );

      await loadDashboardData();
    } catch (err) {
      console.error("Application deletion error:", err);
      setError(err.message || "Unable to delete application.");
    }
  }

  // --------------------------------------------------
  // DOCUMENT MANAGEMENT
  // --------------------------------------------------

  async function handleDocumentUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) return;

    const allowedExtensions = [".jpg", ".jpeg", ".png"];

    const extension = file.name
      .slice(file.name.lastIndexOf("."))
      .toLowerCase();

    if (!allowedExtensions.includes(extension)) {
      setDocumentError("Please upload a JPG, JPEG, or PNG image.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setDocumentError("File size must not exceed 5 MB.");
      return;
    }

    try {
      setDocumentBusy(true);
      setDocumentError("");
      setError("");

      await uploadDocument(file);

      showSuccess("Document uploaded and processed successfully.");

      await loadDashboardData();
    } catch (err) {
      console.error("Document upload error:", err);
      setDocumentError(err.message || "Unable to upload document.");
    } finally {
      setDocumentBusy(false);
    }
  }

  function openDocumentEditor(document) {
    setSelectedDocument(document);

    setDocumentTypeDraft(document.document_type || "");

    setDocumentFieldsDraft(
      JSON.stringify(document.fields || {}, null, 2)
    );

    setDocumentDraftError("");
    setDocumentModalOpen(true);
  }

  async function handleDocumentUpdate(event) {
    event.preventDefault();

    let extractedFields;

    try {
      extractedFields = JSON.parse(documentFieldsDraft);

      if (
        !extractedFields ||
        Array.isArray(extractedFields) ||
        typeof extractedFields !== "object"
      ) {
        throw new Error("Extracted fields must be a JSON object.");
      }
    } catch (err) {
      setDocumentDraftError(
        err.message || "Enter valid JSON for extracted fields."
      );
      return;
    }

    if (!documentTypeDraft.trim()) {
      setDocumentDraftError("Document type is required.");
      return;
    }

    try {
      setDocumentBusy(true);
      setDocumentDraftError("");

      await updateDocument(selectedDocument.id, {
        document_type: documentTypeDraft.trim(),
        extracted_fields: extractedFields,
      });

      setDocumentModalOpen(false);
      setSelectedDocument(null);

      showSuccess("Document details updated successfully.");

      await loadDashboardData();
    } catch (err) {
      console.error("Document update error:", err);

      setDocumentDraftError(
        err.message || "Unable to update document."
      );
    } finally {
      setDocumentBusy(false);
    }
  }

  async function handleDocumentDelete(document) {
    const confirmed = window.confirm(
      `Delete ${document.filename}? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setDocumentBusy(true);
      setDocumentError("");

      await deleteDocument(document.id);

      showSuccess(
        `Document #${document.id} deleted successfully.`
      );

      if (selectedDocument?.id === document.id) {
        setSelectedDocument(null);
        setDocumentModalOpen(false);
      }

      await loadDashboardData();
    } catch (err) {
      console.error("Document deletion error:", err);
      setDocumentError(err.message || "Unable to delete document.");
    } finally {
      setDocumentBusy(false);
    }
  }

  // --------------------------------------------------
  // AI ASSISTANT - RAG QUESTION ANSWERING
  // --------------------------------------------------

  async function submitAssistantQuestion(question) {
    const cleanedQuestion = question.trim();

    if (cleanedQuestion.length < 3) {
      setAssistantError("Please enter a valid question.");
      return;
    }

    if (assistantLoading) return;

    try {
      setAssistantLoading(true);
      setAssistantError("");

      const result = await askPassportQuestion(cleanedQuestion);

      setAssistantMessages((previous) => [
        ...previous,
        {
          id: `${Date.now()}-${previous.length}`,
          question: cleanedQuestion,
          answer: result.answer,
          sources: Array.isArray(result.sources)
            ? result.sources
            : [],
        },
      ]);

      setAssistantQuestion("");
    } catch (err) {
      console.error("AI Assistant error:", err);

      setAssistantError(
        err.message || "Unable to get an answer. Please try again."
      );
    } finally {
      setAssistantLoading(false);
    }
  }

  async function handleAssistantSubmit(event) {
    event.preventDefault();
    await submitAssistantQuestion(assistantQuestion);
  }

  function handleSuggestedQuestion(question) {
    setAssistantQuestion(question);
    submitAssistantQuestion(question);
  }

  function clearAssistantConversation() {
    if (assistantLoading) return;

    setAssistantMessages([]);
    setAssistantQuestion("");
    setAssistantError("");
  }

  // --------------------------------------------------
  // DASHBOARD STATISTICS
  // --------------------------------------------------

  const totalApplications = applications.length;

  const completedApplications = applications.filter((item) =>
    ["completed", "approved"].includes(
      item.application_status?.toLowerCase()
    )
  ).length;

  const inProgressApplications = applications.filter((item) =>
    ["submitted", "pending", "in_progress"].includes(
      item.application_status?.toLowerCase()
    )
  ).length;

  const stats = [
    {
      label: "Total applications",
      value: totalApplications,
      icon: FileText,
      note: "Across all services",
    },
    {
      label: "In progress",
      value: inProgressApplications,
      icon: Clock3,
      note: "Currently active",
    },
    {
      label: "Completed",
      value: completedApplications,
      icon: CheckCircle2,
      note: "Successfully finished",
    },
    {
      label: "Documents stored",
      value: documents.length,
      icon: FolderOpen,
      note: "In your document vault",
    },
  ];

  // --------------------------------------------------
  // FILTER APPLICATIONS
  // --------------------------------------------------

  const filteredApplications = useMemo(() => {
    const term = searchTerm.trim().toLowerCase();

    return applications.filter((item) => {
      const matchesSearch =
        !term ||
        String(item.id).includes(term) ||
        (item.applicant_name || "").toLowerCase().includes(term) ||
        getApplicationTitle(item.service_type)
          .toLowerCase()
          .includes(term);

      const status =
        item.application_status?.toLowerCase() || "unknown";

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "in_progress" &&
          ["submitted", "pending", "in_progress"].includes(status)) ||
        (statusFilter === "completed" &&
          ["completed", "approved"].includes(status)) ||
        (statusFilter === "draft" && status === "draft") ||
        (statusFilter === "rejected" && status === "rejected");

      return matchesSearch && matchesStatus;
    });
  }, [applications, searchTerm, statusFilter]);

  // --------------------------------------------------
  // FILTER DOCUMENTS
  // --------------------------------------------------

  const filteredDocuments = useMemo(() => {
    const term = documentSearch.trim().toLowerCase();

    return documents.filter((document) => {
      return (
        !term ||
        String(document.id).includes(term) ||
        (document.filename || "").toLowerCase().includes(term) ||
        (document.document_type || "").toLowerCase().includes(term)
      );
    });
  }, [documents, documentSearch]);

  // --------------------------------------------------
  // RENDER
  // --------------------------------------------------

  return (
    <div className="min-h-screen bg-[#F8F5EC] text-[#183D32]">
      <div className="flex min-h-screen">

        {/* SIDEBAR */}

        <aside
          className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-[#E7E3D8] bg-[#FFFCF5] px-5 py-6 transition-transform lg:static lg:translate-x-0 ${
            mobileMenuOpen ? "translate-x-0" : "-translate-x-full"
          }`}
        >
          <div className="mb-12 flex items-center gap-3 px-2">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#183D32] text-[#F8F5EC]">
              <Landmark size={23} />
            </div>

            <div>
              <h1 className="text-xl font-bold tracking-tight">
                NagrikAI
              </h1>
              <p className="text-[10px] font-semibold tracking-[0.18em] text-[#819083]">
                CITIZEN SERVICES
              </p>
            </div>
          </div>

          <p className="mb-4 px-3 text-[10px] font-bold uppercase tracking-[0.18em] text-[#A0A99E]">
            Workspace
          </p>

          <nav className="flex-1 space-y-1">
            {navigation.map(({ label, icon: Icon }) => (
              <button
                key={label}
                onClick={() => changePage(label)}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm font-medium transition ${
                  activePage === label
                    ? "bg-[#EAF0E9] text-[#183D32]"
                    : "text-[#788579] hover:bg-[#F4F2EA] hover:text-[#183D32]"
                }`}
              >
                <Icon size={18} />
                {label}

                {label === "AI Assistant" && (
                  <span className="ml-auto rounded-full bg-[#D6C29B] px-2 py-0.5 text-[9px] font-bold text-[#493E2D]">
                    AI
                  </span>
                )}
              </button>
            ))}
          </nav>

          <div className="rounded-2xl bg-[#183D32] p-4 text-[#FFFCF5]">
            <div className="mb-3 flex items-center gap-2">
              <Sparkles size={17} className="text-[#D6C29B]" />
              <span className="text-sm font-semibold">
                Need assistance?
              </span>
            </div>

            <p className="mb-4 text-xs leading-5 text-[#D4E0D5]">
              Let NagrikAI guide you through your government paperwork.
            </p>

            <button
              onClick={() => changePage("AI Assistant")}
              className="flex w-full items-center justify-between rounded-lg bg-[#F8F5EC] px-3 py-2.5 text-xs font-semibold text-[#183D32] hover:bg-white"
            >
              Ask AI Assistant <ArrowRight size={15} />
            </button>
          </div>

          <button
            onClick={() => changePage("Settings")}
            className="mt-5 flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-[#788579] hover:bg-[#F4F2EA]"
          >
            <Settings size={18} /> Settings
          </button>
        </aside>

        {/* MAIN CONTENT */}

        <main className="min-w-0 flex-1">

          {/* HEADER */}

          <header className="sticky top-0 z-30 flex h-[76px] items-center justify-between border-b border-[#E7E3D8] bg-[#FFFCF5]/95 px-5 backdrop-blur md:px-9">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="rounded-lg p-2 hover:bg-[#F0EEE5] lg:hidden"
                aria-label="Toggle navigation"
              >
                <Menu size={21} />
              </button>

              <div>
                <p className="text-xs text-[#8A968A]">
                  Welcome to your workspace
                </p>
                <h2 className="text-lg font-semibold">{activePage}</h2>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <div className="hidden items-center gap-2 rounded-full border border-[#E7E3D8] bg-white px-3 py-2 text-xs text-[#829083] sm:flex">
                <span className="h-2 w-2 rounded-full bg-[#6C9A76]" />
                Secure workspace
              </div>

              <button
                className="relative rounded-full p-2 text-[#788579] hover:bg-[#F0EEE5]"
                aria-label="Notifications"
              >
                <Bell size={19} />
                <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-[#C28B54]" />
              </button>

              <div className="flex items-center gap-2 rounded-full bg-[#F0EEE5] py-1 pl-1 pr-3">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[#D6C29B] text-xs font-bold text-[#493E2D]">
                  V
                </div>
                <span className="hidden text-xs font-semibold sm:block">
                  Citizen
                </span>
                <ChevronDown size={14} />
              </div>
            </div>
          </header>

          <div className="mx-auto max-w-7xl px-5 py-8 md:px-9">

            {/* GLOBAL MESSAGES */}

            {error && (
              <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
                <AlertCircle size={18} className="mt-0.5 shrink-0" />
                <p>{error}</p>
              </div>
            )}

            {success && (
              <div className="mb-5 flex items-start gap-3 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-800">
                <CheckCircle2 size={18} className="mt-0.5 shrink-0" />
                <p>{success}</p>
              </div>
            )}

            {/* ==========================================
                OVERVIEW PAGE
            ========================================== */}

            {activePage === "Overview" && (
              <>
                <section className="mb-8">
                  <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.16em] text-[#879386]">
                    <Sparkles size={14} />
                    YOUR CITIZEN SERVICES DASHBOARD
                  </div>

                  <h1 className="text-3xl font-semibold tracking-tight md:text-4xl">
                    Government services, made simpler.
                  </h1>

                  <p className="mt-3 max-w-2xl text-sm leading-6 text-[#849083]">
                    Manage your applications, organize your documents and
                    get assistance with your paperwork in one place.
                  </p>
                </section>

                <section className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                  {stats.map(({ label, value, icon: Icon, note }) => (
                    <div
                      key={label}
                      className="rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-5"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                          <Icon size={19} />
                        </div>
                        <ArrowUpRight
                          size={17}
                          className="text-[#A2AA9E]"
                        />
                      </div>

                      <p className="mt-5 text-3xl font-semibold">
                        {loading ? "—" : value}
                      </p>

                      <p className="mt-1 text-sm font-semibold">{label}</p>
                      <p className="mt-1 text-xs text-[#929B90]">{note}</p>
                    </div>
                  ))}
                </section>

                <section className="grid grid-cols-1 gap-5 lg:grid-cols-3">
                  <div className="rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-6 lg:col-span-2">
                    <div className="mb-5 flex items-center justify-between">
                      <div>
                        <h2 className="text-lg font-semibold">
                          Recent applications
                        </h2>
                        <p className="mt-1 text-xs text-[#929B90]">
                          Your latest application activity
                        </p>
                      </div>

                      <button
                        onClick={() => changePage("My Applications")}
                        className="text-xs font-bold text-[#39735B] hover:underline"
                      >
                        View all
                      </button>
                    </div>

                    {loading ? (
                      <p className="py-8 text-center text-sm text-[#929B90]">
                        Loading applications...
                      </p>
                    ) : applications.length === 0 ? (
                      <div className="rounded-xl bg-[#F5F3EB] px-5 py-8 text-center">
                        <FileText
                          size={25}
                          className="mx-auto text-[#91A092]"
                        />
                        <p className="mt-3 text-sm font-semibold">
                          No applications yet
                        </p>
                        <p className="mt-1 text-xs text-[#929B90]">
                          Create your first application to get started.
                        </p>
                        <button
                          onClick={openCreateModal}
                          className="mt-4 rounded-xl bg-[#183D32] px-4 py-2.5 text-xs font-semibold text-white"
                        >
                          Create application
                        </button>
                      </div>
                    ) : (
                      <div className="space-y-3">
                        {applications.slice(0, 4).map((application) => (
                          <div
                            key={application.id}
                            className="flex flex-col justify-between gap-3 rounded-xl border border-[#EEEAE0] p-4 sm:flex-row sm:items-center"
                          >
                            <div>
                              <p className="text-sm font-semibold">
                                {getApplicationTitle(application.service_type)}
                              </p>
                              <p className="mt-1 text-xs text-[#929B90]">
                                {application.applicant_name} · Application #
                                {application.id}
                              </p>
                            </div>

                            <span
                              className={`w-fit rounded-full px-3 py-1 text-[10px] font-bold ${getStatusClasses(
                                application.application_status
                              )}`}
                            >
                              {getStatusLabel(application.application_status)}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="rounded-2xl bg-[#183D32] p-6 text-[#FFFCF5]">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#315C49] text-[#E8D8B5]">
                      <Sparkles size={21} />
                    </div>

                    <h2 className="mt-5 text-xl font-semibold">
                      Your AI paperwork assistant
                    </h2>

                    <p className="mt-3 text-sm leading-6 text-[#D4E0D5]">
                      Ask passport-related questions and receive guidance
                      grounded in stored government information.
                    </p>

                    <button
                      onClick={() => changePage("AI Assistant")}
                      className="mt-6 flex w-full items-center justify-between rounded-xl bg-[#F8F5EC] px-4 py-3 text-sm font-semibold text-[#183D32] hover:bg-white"
                    >
                      Ask NagrikAI <ArrowRight size={16} />
                    </button>
                  </div>
                </section>
              </>
            )}

            {/* ==========================================
                APPLICATIONS PAGE
            ========================================== */}

            {activePage === "My Applications" && (
              <>
                <section className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#879386]">
                      APPLICATION WORKSPACE
                    </p>
                    <h1 className="mt-2 text-3xl font-semibold">
                      My Applications
                    </h1>
                    <p className="mt-2 text-sm text-[#849083]">
                      Create, track and manage your government applications.
                    </p>
                  </div>

                  <button
                    onClick={openCreateModal}
                    className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#183D32] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#285643]"
                  >
                    <Plus size={17} />
                    New application
                  </button>
                </section>

                <section className="mb-5 flex flex-col gap-3 rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-4 md:flex-row">
                  <div className="relative flex-1">
                    <Search
                      size={17}
                      className="absolute left-3 top-1/2 -translate-y-1/2 text-[#929B90]"
                    />
                    <input
                      type="text"
                      value={searchTerm}
                      onChange={(event) => setSearchTerm(event.target.value)}
                      placeholder="Search by applicant, service or ID..."
                      className="w-full rounded-xl border border-[#E7E3D8] bg-white py-3 pl-10 pr-4 text-sm outline-none focus:border-[#39735B]"
                    />
                  </div>

                  <select
                    value={statusFilter}
                    onChange={(event) => setStatusFilter(event.target.value)}
                    className="rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none focus:border-[#39735B]"
                  >
                    <option value="all">All statuses</option>
                    <option value="draft">Draft</option>
                    <option value="in_progress">In progress</option>
                    <option value="completed">Completed</option>
                    <option value="rejected">Rejected</option>
                  </select>

                  <button
                    onClick={loadDashboardData}
                    className="inline-flex items-center justify-center gap-2 rounded-xl border border-[#E7E3D8] px-4 py-3 text-sm font-semibold text-[#607466] hover:bg-[#F4F2EA]"
                  >
                    <RefreshCw size={16} />
                    Refresh
                  </button>
                </section>

                <section className="overflow-hidden rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5]">
                  <div className="flex items-center justify-between border-b border-[#EEEAE0] px-5 py-4">
                    <div>
                      <h2 className="font-semibold">Application records</h2>
                      <p className="mt-1 text-xs text-[#929B90]">
                        {filteredApplications.length} record(s) found
                      </p>
                    </div>
                  </div>

                  {loading ? (
                    <p className="py-12 text-center text-sm text-[#929B90]">
                      Loading applications...
                    </p>
                  ) : filteredApplications.length === 0 ? (
                    <div className="px-5 py-14 text-center">
                      <FolderOpen
                        size={30}
                        className="mx-auto text-[#A0AA9F]"
                      />
                      <p className="mt-3 text-sm font-semibold">
                        No applications found
                      </p>
                      <p className="mt-1 text-xs text-[#929B90]">
                        Try changing your search or create a new application.
                      </p>
                    </div>
                  ) : (
                    <div className="divide-y divide-[#EEEAE0]">
                      {filteredApplications.map((application) => (
                        <article
                          key={application.id}
                          className="p-5 transition hover:bg-[#FBFAF5]"
                        >
                          <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
                            <div className="flex items-start gap-3">
                              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                                <FileText size={20} />
                              </div>

                              <div>
                                <h3 className="font-semibold">
                                  {application.applicant_name}
                                </h3>
                                <p className="mt-1 text-xs text-[#929B90]">
                                  {getApplicationTitle(application.service_type)}
                                  {" · "}Application #{application.id}
                                </p>
                                <p className="mt-1 text-xs text-[#929B90]">
                                  Date of birth:{" "}
                                  {formatDate(application.date_of_birth)}
                                </p>
                              </div>
                            </div>

                            <div className="flex flex-wrap items-center gap-2">
                              <span
                                className={`rounded-full px-3 py-1.5 text-[10px] font-bold ${getStatusClasses(
                                  application.application_status
                                )}`}
                              >
                                {getStatusLabel(application.application_status)}
                              </span>

                              <select
                                value={application.application_status || "draft"}
                                onChange={(event) =>
                                  handleStatusChange(
                                    application,
                                    event.target.value
                                  )
                                }
                                className="rounded-lg border border-[#E7E3D8] bg-white px-3 py-2 text-xs outline-none focus:border-[#39735B]"
                                aria-label="Change application status"
                              >
                                {APPLICATION_STATUSES.map((status) => (
                                  <option key={status} value={status}>
                                    {getStatusLabel(status)}
                                  </option>
                                ))}
                              </select>

                              <button
                                onClick={() => openEditModal(application)}
                                className="rounded-lg border border-[#E7E3D8] p-2.5 text-[#607466] hover:bg-[#F0EEE5]"
                                title="Edit application"
                              >
                                <Pencil size={15} />
                              </button>

                              <button
                                onClick={() =>
                                  handleDeleteApplication(application)
                                }
                                className="rounded-lg border border-red-100 p-2.5 text-red-600 hover:bg-red-50"
                                title="Delete application"
                              >
                                <Trash2 size={15} />
                              </button>
                            </div>
                          </div>

                          <div className="mt-4 flex flex-wrap gap-5 text-[11px] text-[#929B90]">
                            <span>
                              Created: {formatDate(application.created_at)}
                            </span>
                            <span>
                              Updated: {formatDate(application.updated_at)}
                            </span>
                          </div>
                        </article>
                      ))}
                    </div>
                  )}
                </section>
              </>
            )}

            {/* ==========================================
                DOCUMENTS PAGE
            ========================================== */}

            {activePage === "Documents" && (
              <>
                <section className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#879386]">
                      DOCUMENT WORKSPACE
                    </p>
                    <h1 className="mt-2 text-3xl font-semibold">
                      My Documents
                    </h1>
                    <p className="mt-2 max-w-2xl text-sm leading-6 text-[#849083]">
                      Upload identity and supporting documents. NagrikAI
                      extracts information, checks completeness and stores
                      the results in your document vault.
                    </p>
                  </div>

                  <label className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl bg-[#183D32] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#285643]">
                    {documentBusy ? (
                      <RefreshCw size={17} className="animate-spin" />
                    ) : (
                      <Upload size={17} />
                    )}

                    {documentBusy ? "Processing..." : "Upload document"}

                    <input
                      type="file"
                      accept=".jpg,.jpeg,.png,image/jpeg,image/png"
                      className="hidden"
                      disabled={documentBusy}
                      onChange={handleDocumentUpload}
                    />
                  </label>
                </section>

                <div className="mb-5 rounded-xl border border-[#E9E5DA] bg-[#FFFCF5] px-4 py-3 text-xs leading-5 text-[#788579]">
                  Supported formats: JPG, JPEG and PNG. Maximum file size:
                  5 MB. PDF files are not supported by the current upload API.
                </div>

                {documentError && (
                  <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
                    <AlertCircle size={18} className="mt-0.5 shrink-0" />
                    <p>{documentError}</p>
                  </div>
                )}

                <section className="mb-5 flex flex-col gap-3 rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-4 sm:flex-row">
                  <div className="relative flex-1">
                    <Search
                      size={17}
                      className="absolute left-3 top-1/2 -translate-y-1/2 text-[#929B90]"
                    />
                    <input
                      type="text"
                      value={documentSearch}
                      onChange={(event) =>
                        setDocumentSearch(event.target.value)
                      }
                      placeholder="Search by filename, document type or ID..."
                      className="w-full rounded-xl border border-[#E7E3D8] bg-white py-3 pl-10 pr-4 text-sm outline-none focus:border-[#39735B]"
                    />
                  </div>

                  <button
                    onClick={loadDashboardData}
                    disabled={loading || documentBusy}
                    className="inline-flex items-center justify-center gap-2 rounded-xl border border-[#E7E3D8] px-4 py-3 text-sm font-semibold text-[#607466] hover:bg-[#F4F2EA] disabled:opacity-50"
                  >
                    <RefreshCw size={16} />
                    Refresh documents
                  </button>
                </section>

                <section className="overflow-hidden rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5]">
                  <div className="flex flex-col justify-between gap-2 border-b border-[#EEEAE0] px-5 py-4 sm:flex-row sm:items-center">
                    <div>
                      <h2 className="font-semibold">Document records</h2>
                      <p className="mt-1 text-xs text-[#929B90]">
                        {filteredDocuments.length} document(s) found
                      </p>
                    </div>

                    <span className="text-xs text-[#929B90]">
                      Stored in your NagrikAI database
                    </span>
                  </div>

                  {loading ? (
                    <p className="py-12 text-center text-sm text-[#929B90]">
                      Loading documents...
                    </p>
                  ) : filteredDocuments.length === 0 ? (
                    <div className="px-5 py-14 text-center">
                      <FolderOpen
                        size={32}
                        className="mx-auto text-[#A0AA9F]"
                      />
                      <p className="mt-3 text-sm font-semibold">
                        No documents found
                      </p>
                      <p className="mt-1 text-xs text-[#929B90]">
                        Upload a JPG, JPEG or PNG document to get started.
                      </p>
                    </div>
                  ) : (
                    <div className="divide-y divide-[#EEEAE0]">
                      {filteredDocuments.map((document) => (
                        <article
                          key={document.id}
                          className="p-5 transition hover:bg-[#FBFAF5]"
                        >
                          <div className="flex flex-col justify-between gap-4 xl:flex-row xl:items-start">
                            <div className="flex min-w-0 items-start gap-3">
                              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                                <FileText size={20} />
                              </div>

                              <div className="min-w-0">
                                <h3 className="break-all text-sm font-semibold">
                                  {document.filename}
                                </h3>
                                <p className="mt-1 text-xs text-[#929B90]">
                                  Document #{document.id} ·{" "}
                                  {document.document_type || "Unclassified"}
                                </p>
                                <p className="mt-1 text-xs text-[#929B90]">
                                  Uploaded: {formatDate(document.upload_time)}
                                </p>
                              </div>
                            </div>

                            <div className="flex flex-wrap items-center gap-2">
                              <span className="rounded-full bg-[#EAF0E9] px-3 py-1.5 text-[10px] font-bold text-[#39735B]">
                                AI confidence:{" "}
                                {document.confidence ?? "N/A"}
                                {document.confidence != null ? "%" : ""}
                              </span>

                              <span
                                className={`rounded-full px-3 py-1.5 text-[10px] font-bold ${
                                  document.validation?.is_complete
                                    ? "bg-[#E6EFE6] text-[#39735B]"
                                    : "bg-[#F4EBD8] text-[#96783F]"
                                }`}
                              >
                                {document.validation?.is_complete
                                  ? "Complete"
                                  : "Needs review"}
                              </span>

                              <button
                                onClick={() => openDocumentEditor(document)}
                                className="rounded-lg border border-[#E7E3D8] p-2.5 text-[#607466] hover:bg-[#F0EEE5]"
                                title="View and edit document"
                              >
                                <Pencil size={15} />
                              </button>

                              <button
                                onClick={() => handleDocumentDelete(document)}
                                disabled={documentBusy}
                                className="rounded-lg border border-red-100 p-2.5 text-red-600 hover:bg-red-50 disabled:opacity-50"
                                title="Delete document"
                              >
                                <Trash2 size={15} />
                              </button>
                            </div>
                          </div>

                          <div className="mt-4 grid gap-3 md:grid-cols-2">
                            <div className="rounded-xl bg-[#F5F3EB] p-3">
                              <p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#929B90]">
                                Extracted fields
                              </p>

                              {Object.keys(document.fields || {}).length ===
                              0 ? (
                                <p className="mt-2 text-xs text-[#929B90]">
                                  No extracted fields available.
                                </p>
                              ) : (
                                <div className="mt-2 space-y-1">
                                  {Object.entries(document.fields || {})
                                    .slice(0, 4)
                                    .map(([key, value]) => (
                                      <p
                                        key={key}
                                        className="break-words text-xs text-[#607466]"
                                      >
                                        <span className="font-semibold">
                                          {key}:
                                        </span>{" "}
                                        {String(value ?? "—")}
                                      </p>
                                    ))}

                                  {Object.keys(document.fields || {}).length >
                                    4 && (
                                    <p className="pt-1 text-[10px] text-[#929B90]">
                                      Open document to view all fields.
                                    </p>
                                  )}
                                </div>
                              )}
                            </div>

                            <div className="rounded-xl bg-[#F5F3EB] p-3">
                              <p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#929B90]">
                                Validation
                              </p>

                              {document.validation?.missing_fields?.length >
                              0 ? (
                                <p className="mt-2 text-xs text-[#96783F]">
                                  Missing:{" "}
                                  {document.validation.missing_fields.join(
                                    ", "
                                  )}
                                </p>
                              ) : (
                                <p className="mt-2 text-xs text-[#607466]">
                                  No missing fields reported.
                                </p>
                              )}

                              {document.validation?.warnings?.length > 0 && (
                                <p className="mt-1 text-xs text-[#96783F]">
                                  {document.validation.warnings.length}{" "}
                                  warning(s) reported.
                                </p>
                              )}
                            </div>
                          </div>
                        </article>
                      ))}
                    </div>
                  )}
                </section>
              </>
            )}

            {/* ==========================================
                AI ASSISTANT PAGE
            ========================================== */}

            {activePage === "AI Assistant" && (
              <section className="mx-auto max-w-4xl">

                {/* Assistant heading */}

                <div className="mb-7">
                  <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.16em] text-[#879386]">
                    <Sparkles size={15} />
                    RETRIEVAL-AUGMENTED GENERATION
                  </div>

                  <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                    <div>
                      <h1 className="text-3xl font-semibold tracking-tight">
                        NagrikAI Assistant
                      </h1>

                      <p className="mt-2 max-w-2xl text-sm leading-6 text-[#849083]">
                        Ask questions about Indian passport documents and
                        procedures. NagrikAI retrieves relevant government
                        information and generates an answer with sources.
                      </p>
                    </div>

                    {assistantMessages.length > 0 && (
                      <button
                        onClick={clearAssistantConversation}
                        disabled={assistantLoading}
                        className="inline-flex items-center justify-center gap-2 rounded-xl border border-[#E7E3D8] bg-[#FFFCF5] px-4 py-2.5 text-xs font-semibold text-[#607466] hover:bg-[#F4F2EA] disabled:opacity-50"
                      >
                        <RefreshCw size={14} />
                        Clear conversation
                      </button>
                    )}
                  </div>
                </div>

                {/* Trust information */}

                <div className="mb-6 grid gap-3 sm:grid-cols-3">
                  <div className="flex items-center gap-3 rounded-xl border border-[#E9E5DA] bg-[#FFFCF5] p-4">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#EAF0E9] text-[#39735B]">
                      <ShieldCheck size={19} />
                    </div>
                    <div>
                      <p className="text-xs font-semibold">
                        Verified sources
                      </p>
                      <p className="mt-1 text-[10px] text-[#929B90]">
                        Trusted knowledge base
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 rounded-xl border border-[#E9E5DA] bg-[#FFFCF5] p-4">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#EAF0E9] text-[#39735B]">
                      <BookOpen size={19} />
                    </div>
                    <div>
                      <p className="text-xs font-semibold">
                        RAG-powered answers
                      </p>
                      <p className="mt-1 text-[10px] text-[#929B90]">
                        Semantic information retrieval
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 rounded-xl border border-[#E9E5DA] bg-[#FFFCF5] p-4">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#EAF0E9] text-[#39735B]">
                      <ShieldCheck size={19} />
                    </div>
                    <div>
                      <p className="text-xs font-semibold">
                        Cautious responses
                      </p>
                      <p className="mt-1 text-[10px] text-[#929B90]">
                        Abstains when context is insufficient
                      </p>
                    </div>
                  </div>
                </div>

                {/* Conversation area */}

                <div className="overflow-hidden rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] shadow-sm">

                  {/* Conversation header */}

                  <div className="flex items-center justify-between border-b border-[#EEEAE0] px-5 py-4">
                    <div className="flex items-center gap-3">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#183D32] text-[#F8F5EC]">
                        <Bot size={21} />
                      </div>

                      <div>
                        <h2 className="text-sm font-semibold">
                          NagrikAI
                        </h2>

                        <p className="mt-1 flex items-center gap-1.5 text-[10px] text-[#819083]">
                          <span className="h-2 w-2 rounded-full bg-[#6C9A76]" />
                          Passport assistance
                        </p>
                      </div>
                    </div>

                    <span className="rounded-full bg-[#EAF0E9] px-3 py-1.5 text-[10px] font-semibold text-[#39735B]">
                      AI Assistant
                    </span>
                  </div>

                  {/* Messages */}

                  <div className="max-h-[560px] min-h-[300px] space-y-6 overflow-y-auto bg-[#FBFAF5] p-5 sm:p-7">

                    {/* Welcome message */}

                    {assistantMessages.length === 0 && (
                      <div className="mx-auto max-w-xl py-8 text-center">
                        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-[#EAF0E9] text-[#39735B]">
                          <Bot size={32} />
                        </div>

                        <h3 className="mt-5 text-xl font-semibold">
                          How can I help you?
                        </h3>

                        <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-[#849083]">
                          Ask me a question about Indian passport documents.
                          I will search the available verified knowledge
                          and provide an answer with source references.
                        </p>

                        <div className="mt-7 text-left">
                          <p className="mb-3 text-[10px] font-bold uppercase tracking-[0.14em] text-[#929B90]">
                            Suggested questions
                          </p>

                          <div className="space-y-2">
                            {suggestedQuestions.map((question) => (
                              <button
                                key={question}
                                onClick={() =>
                                  handleSuggestedQuestion(question)
                                }
                                disabled={assistantLoading}
                                className="flex w-full items-center justify-between gap-3 rounded-xl border border-[#E9E5DA] bg-[#FFFCF5] px-4 py-3 text-left text-xs font-medium text-[#52675A] transition hover:border-[#A8B9A8] hover:bg-[#F2F5EE] disabled:cursor-not-allowed disabled:opacity-50"
                              >
                                <span>{question}</span>
                                <ArrowRight
                                  size={15}
                                  className="shrink-0"
                                />
                              </button>
                            ))}
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Conversation history */}

                    {assistantMessages.map((message) => (
                      <div key={message.id} className="space-y-4">

                        {/* User question */}

                        <div className="flex justify-end">
                          <div className="max-w-[90%] rounded-2xl rounded-br-sm bg-[#183D32] px-4 py-3 text-sm leading-6 text-white sm:max-w-[80%]">
                            {message.question}
                          </div>
                        </div>

                        {/* AI answer */}

                        <div className="flex items-start gap-3">
                          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                            <Bot size={19} />
                          </div>

                          <div className="min-w-0 flex-1 rounded-2xl rounded-tl-sm border border-[#E9E5DA] bg-[#FFFCF5] p-4">
                            <p className="mb-3 text-xs font-bold text-[#39735B]">
                              NagrikAI
                            </p>

                            <div className="whitespace-pre-wrap break-words text-sm leading-7 text-[#52675A]">
                              {message.answer}
                            </div>

                            {/* Sources */}

                            {message.sources.length > 0 && (
                              <div className="mt-5 border-t border-[#EEEAE0] pt-4">
                                <div className="mb-3 flex items-center gap-2">
                                  <BookOpen
                                    size={15}
                                    className="text-[#39735B]"
                                  />
                                  <h4 className="text-xs font-bold text-[#52675A]">
                                    Retrieved sources
                                  </h4>
                                </div>

                                <div className="space-y-2">
                                  {message.sources.map((source, index) => (
                                    <div
                                      key={`${source.url}-${index}`}
                                      className="rounded-xl bg-[#F5F3EB] p-3"
                                    >
                                      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                                        <div className="min-w-0">
                                          <p className="text-xs font-semibold text-[#52675A]">
                                            {source.title}
                                          </p>

                                          <p className="mt-1 text-[10px] text-[#929B90]">
                                            {source.authority}
                                          </p>
                                        </div>

                                        <span className="w-fit rounded-full bg-[#E6EFE6] px-2.5 py-1 text-[10px] font-semibold text-[#39735B]">
                                          Score:{" "}
                                          {Number(
                                            source.similarity_score
                                          ).toFixed(2)}
                                        </span>
                                      </div>

                                      {source.url &&
                                        /^https?:\/\//i.test(source.url) && (
                                          <a
                                            href={source.url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-[#39735B] hover:underline"
                                          >
                                            View official source
                                            <ExternalLink size={12} />
                                          </a>
                                        )}
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}

                            {message.sources.length === 0 && (
                              <div className="mt-4 rounded-xl border border-[#EEEAE0] bg-[#F5F3EB] p-3">
                                <p className="text-xs leading-5 text-[#788579]">
                                  No relevant verified source was retrieved
                                  from the current knowledge base. Please
                                  verify information through the appropriate
                                  official government website.
                                </p>
                              </div>
                            )}

                            <div className="mt-4 border-t border-[#EEEAE0] pt-3">
                              <p className="text-[10px] leading-5 text-[#929B90]">
                                NagrikAI provides AI-generated guidance.
                                Final document verification and decisions
                                are made by the relevant government authority.
                              </p>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}

                    {/* Loading indicator */}

                    {assistantLoading && (
                      <div className="flex items-start gap-3">
                        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                          <Bot size={19} />
                        </div>

                        <div className="rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] px-4 py-4">
                          <div className="flex items-center gap-2 text-xs text-[#788579]">
                            <RefreshCw
                              size={14}
                              className="animate-spin"
                            />
                            Searching government knowledge and generating
                            your answer...
                          </div>
                        </div>
                      </div>
                    )}

                    <div />
                  </div>

                  {/* Question input */}

                  <div className="border-t border-[#EEEAE0] bg-[#FFFCF5] p-4 sm:p-5">

                    {assistantError && (
                      <div className="mb-3 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                        <AlertCircle
                          size={15}
                          className="mt-0.5 shrink-0"
                        />
                        <p>{assistantError}</p>
                      </div>
                    )}

                    <form
                      onSubmit={handleAssistantSubmit}
                      className="flex items-end gap-3"
                    >
                      <div className="flex-1">
                        <label
                          htmlFor="assistant-question"
                          className="mb-2 block text-[10px] font-bold uppercase tracking-[0.12em] text-[#929B90]"
                        >
                          Ask your question
                        </label>

                        <textarea
                          id="assistant-question"
                          value={assistantQuestion}
                          onChange={(event) =>
                            setAssistantQuestion(event.target.value)
                          }
                          onKeyDown={(event) => {
                            if (
                              event.key === "Enter" &&
                              !event.shiftKey
                            ) {
                              event.preventDefault();

                              if (!assistantLoading) {
                                submitAssistantQuestion(assistantQuestion);
                              }
                            }
                          }}
                          placeholder="Ask about Indian passport requirements..."
                          rows={2}
                          maxLength={1000}
                          disabled={assistantLoading}
                          className="w-full resize-none rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm leading-6 text-[#183D32] outline-none transition placeholder:text-[#A2AA9E] focus:border-[#39735B] disabled:bg-[#F5F3EB]"
                        />

                        <p className="mt-1 text-right text-[10px] text-[#929B90]">
                          {assistantQuestion.length}/1000 characters
                        </p>
                      </div>

                      <button
                        type="submit"
                        disabled={
                          assistantLoading ||
                          assistantQuestion.trim().length < 3
                        }
                        className="mb-5 flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#183D32] text-white transition hover:bg-[#285643] disabled:cursor-not-allowed disabled:opacity-40"
                        title="Send question"
                        aria-label="Send question"
                      >
                        {assistantLoading ? (
                          <RefreshCw
                            size={19}
                            className="animate-spin"
                          />
                        ) : (
                          <Send size={19} />
                        )}
                      </button>
                    </form>

                    <p className="mt-2 text-[10px] leading-5 text-[#929B90]">
                      NagrikAI currently answers using its available Indian
                      passport knowledge base. It may not have information
                      for every government service or situation.
                    </p>
                  </div>
                </div>
              </section>
            )}

            {/* ==========================================
                OTHER WORKSPACE SECTIONS
            ========================================== */}

            {activePage !== "Overview" &&
              activePage !== "My Applications" &&
              activePage !== "Documents" &&
              activePage !== "AI Assistant" && (
                <section className="rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-8">
                  <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-[#EAF0E9] text-[#39735B]">
                    {activePage === "Document Checklist" ? (
                      <ClipboardCheck />
                    ) : (
                      <Settings />
                    )}
                  </div>

                  <h1 className="text-2xl font-semibold">{activePage}</h1>

                  <p className="mt-2 max-w-xl text-sm leading-6 text-[#849083]">
                    This section is the next part of the NagrikAI workspace.
                    Your My Applications, Documents and AI Assistant pages
                    are connected to the live APIs.
                  </p>

                  <button
                    onClick={() => changePage("Overview")}
                    className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#183D32] px-4 py-3 text-sm font-semibold text-white"
                  >
                    Back to overview <ArrowRight size={16} />
                  </button>
                </section>
              )}

            {/* FOOTER */}

            <footer className="mt-9 flex flex-col justify-between gap-2 border-t border-[#E7E3D8] pt-5 text-[10px] text-[#929B90] sm:flex-row">
              <p>© 2026 NagrikAI. Your citizen services companion.</p>

              <p className="flex items-center gap-1">
                <CircleHelp size={12} />
                AI-generated guidance is subject to official verification.
              </p>
            </footer>
          </div>
        </main>
      </div>

      {/* ==========================================
          DOCUMENT EDIT MODAL
      ========================================== */}

      {documentModalOpen && selectedDocument && (
        <div className="fixed inset-0 z-[110] flex items-center justify-center overflow-y-auto bg-black/40 p-4">
          <div className="my-auto w-full max-w-2xl rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-6 shadow-2xl">
            <div className="mb-5 flex items-start justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#849283]">
                  DOCUMENT WORKSPACE
                </p>

                <h2 className="mt-2 text-xl font-semibold">
                  Edit extracted information
                </h2>

                <p className="mt-1 break-all text-xs text-[#849083]">
                  {selectedDocument.filename}
                </p>
              </div>

              <button
                onClick={() => {
                  if (!documentBusy) {
                    setDocumentModalOpen(false);
                    setSelectedDocument(null);
                  }
                }}
                disabled={documentBusy}
                className="rounded-lg p-2 hover:bg-[#F0EEE5]"
                aria-label="Close editor"
              >
                <X size={19} />
              </button>
            </div>

            <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="rounded-xl bg-[#F5F3EB] p-3">
                <p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#929B90]">
                  AI confidence
                </p>
                <p className="mt-1 text-lg font-semibold">
                  {selectedDocument.confidence ?? "N/A"}
                  {selectedDocument.confidence != null ? "%" : ""}
                </p>
              </div>

              <div className="rounded-xl bg-[#F5F3EB] p-3">
                <p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#929B90]">
                  Validation status
                </p>
                <p className="mt-1 text-sm font-semibold">
                  {selectedDocument.validation?.is_complete
                    ? "Complete"
                    : "Needs review"}
                </p>
              </div>
            </div>

            {selectedDocument.validation?.missing_fields?.length > 0 && (
              <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50 p-3">
                <p className="text-xs font-semibold text-amber-800">
                  Missing fields
                </p>
                <p className="mt-1 text-xs text-amber-700">
                  {selectedDocument.validation.missing_fields.join(", ")}
                </p>
              </div>
            )}

            {selectedDocument.validation?.warnings?.length > 0 && (
              <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50 p-3">
                <p className="text-xs font-semibold text-amber-800">
                  Validation warnings
                </p>
                <ul className="mt-1 list-inside list-disc text-xs text-amber-700">
                  {selectedDocument.validation.warnings.map(
                    (warning, index) => (
                      <li key={index}>{warning}</li>
                    )
                  )}
                </ul>
              </div>
            )}

            <form onSubmit={handleDocumentUpdate} className="space-y-4">
              <div>
                <label
                  className="mb-2 block text-xs font-semibold text-[#52675A]"
                  htmlFor="document_type_edit"
                >
                  Document type
                </label>

                <input
                  id="document_type_edit"
                  value={documentTypeDraft}
                  onChange={(event) =>
                    setDocumentTypeDraft(event.target.value)
                  }
                  required
                  className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none focus:border-[#39735B]"
                />
              </div>

              <div>
                <label
                  className="mb-2 block text-xs font-semibold text-[#52675A]"
                  htmlFor="document_fields_edit"
                >
                  Extracted fields (JSON)
                </label>

                <textarea
                  id="document_fields_edit"
                  value={documentFieldsDraft}
                  onChange={(event) =>
                    setDocumentFieldsDraft(event.target.value)
                  }
                  rows={10}
                  spellCheck="false"
                  className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 font-mono text-xs outline-none focus:border-[#39735B]"
                />
              </div>

              <p className="text-[11px] leading-5 text-[#929B90]">
                Keep the extracted fields as a valid JSON object. Your
                changes will be saved to the document record.
              </p>

              {documentDraftError && (
                <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                  {documentDraftError}
                </div>
              )}

              <div className="flex flex-col-reverse gap-3 pt-2 sm:flex-row sm:justify-end">
                <button
                  type="button"
                  onClick={() => {
                    if (!documentBusy) {
                      setDocumentModalOpen(false);
                      setSelectedDocument(null);
                    }
                  }}
                  disabled={documentBusy}
                  className="rounded-xl border border-[#E7E3D8] px-5 py-3 text-sm font-semibold text-[#607466]"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={documentBusy}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#183D32] px-5 py-3 text-sm font-semibold text-white disabled:opacity-50"
                >
                  {documentBusy ? (
                    <RefreshCw size={16} className="animate-spin" />
                  ) : (
                    <Save size={16} />
                  )}
                  Save document
                </button>
              </div>
            </form>

            {/* OCR extracted text */}

            <div className="mt-6 border-t border-[#E7E3D8] pt-5">
              <h3 className="text-sm font-semibold">
                OCR extracted text
              </h3>

              <pre className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap rounded-xl bg-[#F5F3EB] p-4 text-xs leading-5 text-[#607466]">
                {selectedDocument.extracted_text ||
                  "No OCR text available."}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* ==========================================
          CREATE / EDIT APPLICATION MODAL
      ========================================== */}

      {modalOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center overflow-y-auto bg-black/40 p-4">
          <div className="my-auto w-full max-w-xl rounded-2xl border border-[#E9E5DA] bg-[#FFFCF5] p-6 shadow-2xl md:p-8">
            <div className="mb-6 flex items-start justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#849283]">
                  APPLICATION WORKSPACE
                </p>

                <h2 className="mt-2 text-2xl font-semibold">
                  {editingApplication
                    ? "Edit application"
                    : "Create application"}
                </h2>

                <p className="mt-1 text-xs text-[#929B90]">
                  Enter the applicant information below.
                </p>
              </div>

              <button
                onClick={closeModal}
                disabled={saving}
                className="rounded-lg p-2 text-[#849083] transition hover:bg-[#F0EEE5] disabled:opacity-50"
                aria-label="Close form"
              >
                <X size={20} />
              </button>
            </div>

            {formError && (
              <div className="mb-5 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                {formError}
              </div>
            )}

            <form onSubmit={handleApplicationSubmit} className="space-y-5">
              <div>
                <label
                  htmlFor="applicant_name"
                  className="mb-2 block text-xs font-semibold text-[#52675A]"
                >
                  Applicant full name
                </label>

                <input
                  id="applicant_name"
                  name="applicant_name"
                  type="text"
                  minLength={2}
                  maxLength={120}
                  required
                  value={formData.applicant_name}
                  onChange={handleFormChange}
                  placeholder="Enter applicant's full name"
                  className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none transition focus:border-[#39735B]"
                />
              </div>

              <div>
                <label
                  htmlFor="date_of_birth"
                  className="mb-2 block text-xs font-semibold text-[#52675A]"
                >
                  Date of birth
                </label>

                <input
                  id="date_of_birth"
                  name="date_of_birth"
                  type="date"
                  required
                  max={getMaximumDateOfBirth()}
                  value={formData.date_of_birth}
                  onChange={handleFormChange}
                  className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none transition focus:border-[#39735B]"
                />

                <p className="mt-1 text-[10px] text-[#929B90]">
                  Applicant must be at least 18 years old.
                </p>
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="service_type"
                    className="mb-2 block text-xs font-semibold text-[#52675A]"
                  >
                    Service type
                  </label>

                  <select
                    id="service_type"
                    name="service_type"
                    value={formData.service_type}
                    onChange={handleFormChange}
                    className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none focus:border-[#39735B]"
                  >
                    <option value="fresh">Fresh passport</option>
                  </select>
                </div>

                <div>
                  <label
                    htmlFor="processing_type"
                    className="mb-2 block text-xs font-semibold text-[#52675A]"
                  >
                    Processing type
                  </label>

                  <select
                    id="processing_type"
                    name="processing_type"
                    value={formData.processing_type}
                    onChange={handleFormChange}
                    className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none focus:border-[#39735B]"
                  >
                    <option value="normal">Normal</option>
                  </select>
                </div>
              </div>

              <div>
                <label
                  htmlFor="citizenship_basis"
                  className="mb-2 block text-xs font-semibold text-[#52675A]"
                >
                  Citizenship basis
                </label>

                <select
                  id="citizenship_basis"
                  name="citizenship_basis"
                  value={formData.citizenship_basis}
                  onChange={handleFormChange}
                  className="w-full rounded-xl border border-[#E7E3D8] bg-white px-4 py-3 text-sm outline-none focus:border-[#39735B]"
                >
                  <option value="birth">By birth</option>
                </select>
              </div>

              {editingApplication && (
                <div className="rounded-xl bg-[#F0F2E9] p-4">
                  <p className="text-xs font-semibold text-[#52675A]">
                    Application ID: {editingApplication.id}
                  </p>

                  <p className="mt-1 text-xs text-[#849083]">
                    Current status:{" "}
                    {getStatusLabel(editingApplication.application_status)}
                  </p>

                  <p className="mt-1 text-[10px] text-[#929B90]">
                    Use the status selector on the application card to
                    update its status.
                  </p>
                </div>
              )}

              <div className="flex flex-col-reverse gap-3 pt-2 sm:flex-row sm:justify-end">
                <button
                  type="button"
                  onClick={closeModal}
                  disabled={saving}
                  className="rounded-xl border border-[#E7E3D8] px-5 py-3 text-sm font-semibold text-[#607466] transition hover:bg-[#F4F2EA] disabled:opacity-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={saving}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#183D32] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#285643] disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {saving ? (
                    <>
                      <RefreshCw size={16} className="animate-spin" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <Save size={16} />
                      {editingApplication
                        ? "Save changes"
                        : "Create application"}
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
