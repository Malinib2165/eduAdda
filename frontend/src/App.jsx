import React, { useEffect, useRef, useState } from "react";
import { NavLink, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from "recharts";
import {
  GraduationCap, TrendingUp, FileText, Compass, BookOpen, UploadCloud,
  Mic, Sun, Moon, LogOut, LayoutDashboard, MessageCircle, X, Send, Copy, Trash2,
} from "lucide-react";
import api from "./services/api";

const FEATURE_ITEMS = [
  { title: "AI Admission Assistant", description: "Get guidance on courses, colleges, eligibility, admissions, and scholarships.", icon: GraduationCap, color: "from-indigo-500 to-violet-500", route: "admissions" },
  { title: "Smart Student Management", description: "Manage student profiles and academic information in one place.", icon: LayoutDashboard, color: "from-sky-500 to-cyan-500", route: "dashboard" },
  { title: "Student Performance Prediction", description: "Understand academic progress and identify improvement areas.", icon: TrendingUp, color: "from-emerald-500 to-teal-500", route: "performance" },
  { title: "AI Resume Analyzer", description: "Analyze resumes and receive transparent ATS-style feedback.", icon: FileText, color: "from-fuchsia-500 to-pink-500", route: "resume" },
  { title: "Career Recommendation Engine", description: "Discover suitable IT and Non-IT career opportunities.", icon: Compass, color: "from-amber-500 to-orange-500", route: "career" },
  { title: "Personalized Learning Path", description: "Generate a customized skill development roadmap for your chosen role.", icon: BookOpen, color: "from-blue-500 to-indigo-500", route: "learning" },
  { title: "AI Mock Interview Assistant", description: "Practice role-specific interviews and receive performance feedback.", icon: Mic, color: "from-rose-500 to-red-500", route: "interview" },
];
const ROUTE_NAMES = ["overview", "dashboard", "admissions", "performance", "resume", "career", "learning", "interview"];

const NAV_ITEMS = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "admissions", label: "AI Admissions", icon: GraduationCap },
  { id: "performance", label: "Performance ML", icon: TrendingUp },
  { id: "resume", label: "AI Resume ATS", icon: FileText },
  { id: "career", label: "Career & Roadmap", icon: Compass },
  { id: "learning", label: "Learning Path", icon: BookOpen },
  { id: "interview", label: "Mock Interview", icon: Mic },
];

const RESUME_TARGET_ROLES = [
  "", "Python Developer", "AI/ML Engineer", "Data Analyst", "Data Scientist",
  "Full-Stack Developer", "Frontend Developer", "Backend Developer", "Cloud Engineer", "Software Engineer",
];
const CAREER_CATEGORIES = {
  IT: ["AI/ML Engineer", "Data Analyst", "Data Scientist", "Python Developer", "Java Developer", "Frontend Developer", "Backend Developer", "Full-Stack Developer", "Software Engineer", "Cloud Engineer", "DevOps Engineer", "Cybersecurity Analyst", "Network Engineer", "Database Administrator", "UI/UX Designer", "QA Engineer", "Business Intelligence Analyst"],
  "Non-IT": ["Human Resources Executive", "Recruiter", "Digital Marketing Executive", "Business Analyst", "Sales Executive", "Customer Support Executive", "Customer Success Associate", "Financial Analyst", "Accountant", "Banking Professional", "Operations Executive", "Business Development Executive", "Content Writer", "Graphic Designer", "Teacher / Educator", "Healthcare Administration", "Supply Chain Executive", "Project Coordinator", "Entrepreneur"],
};

function RouteContent({ children }) {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/overview" replace />} />
      {ROUTE_NAMES.map((route) => <Route key={route} path={`/${route}`} element={<>{children}</>} />)}
      <Route path="*" element={<Navigate to="/overview" replace />} />
    </Routes>
  );
}

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function renderAdmissionAnswer(text) {
  const lines = (text || "").split("\n");
  const blocks = [];
  const inline = (value, keyPrefix) => value.split(/(\*\*[^*]+\*\*)/g).map((part, index) =>
    part.startsWith("**") && part.endsWith("**")
      ? <strong key={`${keyPrefix}-${index}`}>{part.slice(2, -2)}</strong>
      : part
  );
  for (let i = 0; i < lines.length;) {
    if (lines[i].trim().startsWith("|")) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        const cells = lines[i].split("|").slice(1, -1).map((cell) => cell.trim());
        if (!cells.every((cell) => /^:?-{3,}:?$/.test(cell))) rows.push(cells);
        i += 1;
      }
      if (rows.length) blocks.push(<div key={`table-${i}`} className="my-2 overflow-x-auto"><table className="w-full border-collapse text-left text-xs"><tbody>{rows.map((row, rowIndex) => <tr key={rowIndex} className="border-b border-slate-300 dark:border-slate-600">{row.map((cell, cellIndex) => { const Tag = rowIndex === 0 ? "th" : "td"; return <Tag key={cellIndex} className="p-2 align-top">{inline(cell, `table-${rowIndex}-${cellIndex}`)}</Tag>; })}</tr>)}</tbody></table></div>);
      continue;
    }
    if (!lines[i].trim()) { i += 1; continue; }
    const current = lines[i];
    if (/^\s*[-*]\s+/.test(current)) {
      const items = [];
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) { items.push(lines[i].replace(/^\s*[-*]\s+/, "")); i += 1; }
      blocks.push(<ul key={`list-${i}`} className="my-1 list-disc space-y-1 pl-5">{items.map((item, index) => <li key={index}>{inline(item, `list-${index}`)}</li>)}</ul>);
      continue;
    }
    blocks.push(<p key={`line-${i}`} className="my-1">{inline(current, `line-${i}`)}</p>);
    i += 1;
  }
  return blocks;
}

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const [dark, setDark] = useState(true);
  const activeTab = location.pathname.replace(/^\//, "") || "overview";
  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState("login");
  const [form, setForm] = useState({
    full_name: "",
    email: "student@gmail.com",
    password: "Student@123",
    role: "student",
  });
  const [error, setError] = useState("");

  // Module states
  const [profileData, setProfileData] = useState(null);
  const [mgmtData, setMgmtData] = useState(null);
  const [programs, setPrograms] = useState([]);
  const [admissionCourses, setAdmissionCourses] = useState([]);
  const [admissionQuery, setAdmissionQuery] = useState("");
  const [admissionMessages, setAdmissionMessages] = useState([]);
  const [admissionBusy, setAdmissionBusy] = useState(false);
  const [courseSearch, setCourseSearch] = useState("");
  const [admissionKnowledge, setAdmissionKnowledge] = useState([]);
  const [knowledgeForm, setKnowledgeForm] = useState({ title: "", institution: "", category: "admission", academic_year: "", source_url: "" });
  const [knowledgeFile, setKnowledgeFile] = useState(null);
  const [knowledgeStatus, setKnowledgeStatus] = useState("");
  const [knowledgeBusy, setKnowledgeBusy] = useState(false);
  const [selectedCourses, setSelectedCourses] = useState([]);
  const [admissionBudget, setAdmissionBudget] = useState("");
  const [admissionChatOpen, setAdmissionChatOpen] = useState(false);
  const [perfData, setPerfData] = useState(null);
  const [jdText, setJdText] = useState("Looking for Python, FastAPI, SQL, React, and Machine Learning skills.");
  const [resumeResult, setResumeResult] = useState(null);
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeBusy, setResumeBusy] = useState(false);
  const [resumeError, setResumeError] = useState("");
  const [resumeTargetRole, setResumeTargetRole] = useState("");
  const [resumeProgress, setResumeProgress] = useState(0);
  const [resumeDragging, setResumeDragging] = useState(false);
  const [resumeHistory, setResumeHistory] = useState([]);
  const [resumeCompare, setResumeCompare] = useState(null);
  const [resumeImprovement, setResumeImprovement] = useState(null);
  const [resumeImproveBusy, setResumeImproveBusy] = useState(false);
  const [resumeImproveConsent, setResumeImproveConsent] = useState(false);
  const [careerData, setCareerData] = useState(null);
  const [roadmapData, setRoadmapData] = useState(null);
  const [roadmapBusy, setRoadmapBusy] = useState(false);
  const [roadmapError, setRoadmapError] = useState("");
  const [interviewRole, setInterviewRole] = useState("");
  const [interviewCategory, setInterviewCategory] = useState("IT");
  const [interviewExperience, setInterviewExperience] = useState("Fresher");
  const [interviewType, setInterviewType] = useState("Role-Specific Interview");
  const [interviewDifficulty, setInterviewDifficulty] = useState("Beginner");
  const [interviewQuestionCount, setInterviewQuestionCount] = useState(5);
  const [interviewCameraEnabled, setInterviewCameraEnabled] = useState(false);
  const [interviewMicEnabled, setInterviewMicEnabled] = useState(false);
  const [interviewMediaError, setInterviewMediaError] = useState("");
  const [interviewMediaStream, setInterviewMediaStream] = useState(null);
  const [interviewSearch, setInterviewSearch] = useState("");
  const [careerCategory, setCareerCategory] = useState("IT");
  const [careerSearch, setCareerSearch] = useState("");
  const [customCareer, setCustomCareer] = useState("");
  const [careerInterests, setCareerInterests] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState([]);
  const [answerModes, setAnswerModes] = useState([]);
  const [speechMetrics, setSpeechMetrics] = useState([]);
  const [activeSpeechIndex, setActiveSpeechIndex] = useState(null);
  const [speechInterim, setSpeechInterim] = useState("");
  const [speechStatus, setSpeechStatus] = useState("");
  const [videoFeedback, setVideoFeedback] = useState(null);
  const [interviewEval, setInterviewEval] = useState(null);
  const recognitionRef = useRef(null);
  const speechStartedAtRef = useRef(0);
  const latestTranscriptRef = useRef("");
  const interviewVideoRef = useRef(null);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  useEffect(() => {
    const token = localStorage.getItem("eduadda_token");
    if (token) {
      api.get("/auth/me")
        .then((res) => {
          setUser(res.data);
          loadInitialModuleData(res.data.role);
        })
        .catch(() => localStorage.removeItem("eduadda_token"));
    }
  }, []);

  async function loadInitialModuleData(role) {
    try {
      const [profRes, progRes, courseRes, perfRes, careerRes] = await Promise.all([
        api.get("/students/me/profile"),
        api.get("/admissions/programs"),
        api.get("/admissions/courses"),
        api.get("/performance/predict"),
        api.post("/career/recommend", {}),
      ]);
      setProfileData(profRes.data);
      setAdmissionBudget(profRes.data.profile?.budget ? String(profRes.data.profile.budget) : "");
      setPrograms(progRes.data);
      setAdmissionCourses(courseRes.data);
      setPerfData(perfRes.data);
      setCareerData(careerRes.data);
      try {
        const [roadmapRes, historyRes, latestResumeRes] = await Promise.allSettled([
          api.get("/career/roadmap"),
          api.get("/resume/history"),
          api.get("/resume/latest"),
        ]);
        if (roadmapRes.status === "fulfilled") setRoadmapData(roadmapRes.value.data);
        if (historyRes.status === "fulfilled") setResumeHistory(historyRes.value.data);
        if (latestResumeRes.status === "fulfilled") {
          setResumeResult(latestResumeRes.value.data);
          setResumeTargetRole(latestResumeRes.value.data.target_role || profRes.data.profile?.career_goal || "");
        }
      } catch (err) {
        console.error(err);
      }
      const savedGoal = profRes.data.profile?.career_goal || "";
      if (savedGoal) {
        setInterviewRole(savedGoal);
        setResumeTargetRole((current) => current || savedGoal);
        setCareerInterests(profRes.data.profile?.career_interests || []);
      }
      if (role === "admin" || role === "institution") {
        const mgmtRes = await api.get("/management/overview");
        setMgmtData(mgmtRes.data);
      }
      if (role === "admin") {
        const knowledgeRes = await api.get("/admissions/knowledge");
        setAdmissionKnowledge(knowledgeRes.data);
      }
    } catch (err) {
      console.error(err);
    }
  }

  async function handleAuth(e) {
    e.preventDefault();
    setError("");
    try {
      const endpoint = authMode === "login" ? "/auth/login" : "/auth/register";
      const res = await api.post(endpoint, form);
      localStorage.setItem("eduadda_token", res.data.access_token);
      setUser(res.data.user);
      await loadInitialModuleData(res.data.user.role);
    } catch (err) {
      setError(err.response?.data?.detail || "Authentication failed");
    }
  }

  function logout() {
    navigate("/overview", { replace: true });
    localStorage.removeItem("eduadda_token");
    setUser(null);
    setProfileData(null);
    setResumeResult(null);
    setResumeImprovement(null);
    setResumeCompare(null);
    setRoadmapData(null);
    setResumeHistory([]);
    setResumeFile(null);
    setResumeImproveConsent(false);
    setCareerData(null);
    setPerfData(null);
    setRoadmapError("");
    setPrograms([]);
    setAdmissionKnowledge([]);
  }

  async function runAdmissionChat(eventOrQuestion) {
    if (typeof eventOrQuestion !== "string") eventOrQuestion?.preventDefault();
    const question = (typeof eventOrQuestion === "string" ? eventOrQuestion : admissionQuery).trim();
    if (!question || admissionBusy) return;
    const history = admissionMessages.slice(-8).map(({ role, content }) => ({ role, content }));
    setAdmissionMessages((messages) => [...messages, { role: "user", content: question }]);
    setAdmissionQuery("");
    setAdmissionBusy(true);
    try {
      const res = await api.post("/admissions/assistant", {
        query: question,
        percentage_score: null,
        budget: admissionBudget ? Number(admissionBudget) : null,
        program_names: selectedCourses,
        conversation_history: history,
      });
      setAdmissionMessages((messages) => [...messages, {
        role: "assistant",
        content: res.data.answer,
        matches: res.data.matches || [],
        sources: res.data.sources || [],
      }]);
    } catch (err) {
      setAdmissionMessages((messages) => [...messages, {
        role: "assistant",
        content: err.response?.data?.detail || "I couldn't reach the admission assistant. Please try again.",
      }]);
    } finally {
      setAdmissionBusy(false);
    }
  }

  async function uploadAdmissionKnowledge(e) {
    e.preventDefault();
    if (!knowledgeFile || !knowledgeForm.title.trim()) return;
    setKnowledgeBusy(true);
    setKnowledgeStatus("");
    try {
      const data = new FormData();
      Object.entries(knowledgeForm).forEach(([key, value]) => data.append(key, value));
      data.append("file", knowledgeFile);
      await api.post("/admissions/knowledge", data);
      const list = await api.get("/admissions/knowledge");
      setAdmissionKnowledge(list.data);
      setKnowledgeFile(null);
      setKnowledgeForm({ title: "", institution: "", category: "admission", academic_year: "", source_url: "" });
      setKnowledgeStatus("Reference document added to the assistant knowledge base.");
    } catch (err) {
      setKnowledgeStatus(err.response?.data?.detail || "Could not add this document.");
    } finally {
      setKnowledgeBusy(false);
    }
  }

  async function removeAdmissionKnowledge(id) {
    try {
      await api.delete(`/admissions/knowledge/${id}`);
      setAdmissionKnowledge((documents) => documents.filter((document) => document.id !== id));
    } catch (err) {
      setKnowledgeStatus(err.response?.data?.detail || "Could not remove this document.");
    }
  }

  async function runResumeAnalysis(e) {
    e.preventDefault();
    if (!resumeFile) {
      setResumeError("Please upload a PDF or DOCX resume to continue.");
      return;
    }
    const extension = resumeFile.name.toLowerCase().split(".").pop();
    const allowedMimeTypes = ["application/pdf", "application/x-pdf", "application/octet-stream", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"];
    if (!(["pdf", "docx"].includes(extension)) || (resumeFile.type && !allowedMimeTypes.includes(resumeFile.type))) {
      setResumeError("Choose a valid PDF or DOCX file. Legacy .doc files are not supported.");
      return;
    }
    if (resumeFile.size > 10 * 1024 * 1024) {
      setResumeError("Resume files must be 10 MB or smaller.");
      return;
    }
    const previousResumeId = resumeResult?.resume_id;
    setResumeBusy(true);
    setResumeProgress(0);
    setResumeError("");
    setResumeImprovement(null);
    setResumeCompare(null);
    try {
      const formData = new FormData();
      formData.append("file", resumeFile);
      formData.append("jd_text", jdText);
      formData.append("target_role", resumeTargetRole);
      const res = await api.post("/resume/upload", formData, {
        onUploadProgress: (event) => {
          if (event.total) setResumeProgress(Math.round((event.loaded * 100) / event.total));
        },
      });
      setResumeProgress(100);
      setResumeResult(res.data);
      const [careerRes, roadmapRes, historyRes] = await Promise.allSettled([
        api.post("/career/recommend", {}),
        api.post("/career/roadmap/generate", { target_role: resumeTargetRole }),
        api.get("/resume/history"),
      ]);
      if (careerRes.status === "fulfilled") setCareerData(careerRes.value.data);
      if (roadmapRes.status === "fulfilled") setRoadmapData(roadmapRes.value.data);
      if (historyRes.status === "fulfilled") setResumeHistory(historyRes.value.data);
      if (previousResumeId && previousResumeId !== res.data.resume_id) {
        try {
          const comparison = await api.post("/resume/compare", { previous_resume_id: previousResumeId, current_resume_id: res.data.resume_id });
          setResumeCompare(comparison.data);
        } catch {
          // The new report remains usable if the earlier resume is unavailable.
        }
      }
      if (careerRes.status !== "fulfilled" || roadmapRes.status !== "fulfilled") {
        setResumeError("Resume analysis is complete, but career recommendations could not refresh. You can retry from Career & Roadmap.");
      }
    } catch (err) {
      setResumeError(err.response?.data?.detail || "Could not analyze this resume. Please try another file.");
    } finally {
      setResumeBusy(false);
    }
  }

  function acceptResumeFile(file) {
    if (!file) return;
    const extension = file.name.toLowerCase().split(".").pop();
    if (!["pdf", "docx"].includes(extension)) {
      setResumeError("Upload a PDF or DOCX resume. Legacy .doc files are not supported.");
      setResumeFile(null);
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setResumeError("Resume files must be 10 MB or smaller.");
      setResumeFile(null);
      return;
    }
    setResumeFile(file);
    setResumeError("");
  }

  async function requestResumeImprovements() {
    if (!resumeResult?.resume_id) return;
    setResumeImproveBusy(true);
    setResumeError("");
    try {
      const res = await api.post("/resume/improve", { resume_id: resumeResult.resume_id, allow_external_processing: resumeImproveConsent });
      setResumeImprovement(res.data);
    } catch (err) {
      setResumeError(err.response?.data?.detail || "Could not generate resume suggestions.");
    } finally {
      setResumeImproveBusy(false);
    }
  }

  async function generateRoadmap(targetRole) {
    setRoadmapBusy(true);
    setRoadmapError("");
    try {
      const res = await api.post("/career/roadmap/generate", { target_role: targetRole });
      setRoadmapData(res.data);
      setResumeTargetRole(targetRole);
      setCareerData((current) => current ? { ...current, target_role: targetRole } : current);
    } catch (err) {
      setRoadmapError(err.response?.data?.detail || "Could not generate this career roadmap.");
    } finally {
      setRoadmapBusy(false);
    }
  }

  async function toggleRoadmapTopic(topicId) {
    if (!roadmapData) return;
    const completed = Object.values(roadmapData.roadmap || {}).flat().filter((topic) => topic.status === "completed").map((topic) => topic.id);
    const nextCompleted = completed.includes(topicId) ? completed.filter((id) => id !== topicId) : [...completed, topicId];
    const completedProjectIds = (roadmapData.projects || []).filter((project) => project.status === "completed").map((project) => project.id);
    try {
      const res = await api.put("/career/roadmap/progress", { completed_topic_ids: nextCompleted, completed_project_ids: completedProjectIds });
      setRoadmapData((current) => ({ ...current, ...res.data.roadmap }));
      setRoadmapError("");
    } catch (err) {
      setRoadmapError(err.response?.data?.detail || "Could not save roadmap progress.");
    }
  }

  async function toggleRoadmapProject(projectId) {
    if (!roadmapData) return;
    const completedTopicIds = Object.values(roadmapData.roadmap || {}).flat().filter((topic) => topic.status === "completed").map((topic) => topic.id);
    const completed = (roadmapData.projects || []).filter((project) => project.status === "completed").map((project) => project.id);
    const nextCompleted = completed.includes(projectId) ? completed.filter((id) => id !== projectId) : [...completed, projectId];
    try {
      const res = await api.put("/career/roadmap/progress", { completed_topic_ids: completedTopicIds, completed_project_ids: nextCompleted });
      setRoadmapData((current) => ({ ...current, ...res.data.roadmap }));
      setRoadmapError("");
    } catch (err) {
      setRoadmapError(err.response?.data?.detail || "Could not save project progress.");
    }
  }

  async function startInterviewSession() {
    setInterviewEval(null);
    const targetRole = interviewRole.trim() || profileData?.profile?.career_goal || "";
    if (!targetRole) {
      setInterviewMediaError("Choose a job role or set your career goal before starting.");
      return;
    }
    try {
    const res = await api.post("/interview/start", {
      target_role: targetRole, job_category: interviewCategory, experience_level: interviewExperience,
      interview_type: interviewType, difficulty: interviewDifficulty, question_count: Number(interviewQuestionCount),
      skills: profileData?.profile?.skills || [],
    });
    setInterviewRole(res.data.target_role);
    setSessionId(res.data.session_id);
    setQuestions(res.data.questions);
    setAnswers(res.data.questions.map(() => ""));
    setAnswerModes(res.data.questions.map(() => "written"));
    setSpeechMetrics(res.data.questions.map(() => ({})));
    setVideoFeedback(null);
    setSpeechStatus("");
    setInterviewMediaError("");
    } catch (err) {
      setInterviewMediaError(err.response?.data?.detail || "Could not start the interview.");
    }
  }

  async function submitInterviewAnswers(e) {
    e.preventDefault();
    try {
      const res = await api.post("/interview/submit", { session_id: sessionId, answers, answer_modes: answerModes, speech_metrics: speechMetrics });
      res.data.video_feedback = videoFeedback;
      setInterviewEval(res.data);
    } catch (err) {
      setInterviewMediaError(err.response?.data?.detail || "Could not evaluate answers.");
    }
  }

  async function saveCareerGoal(goal, interests = careerInterests) {
    const selected = goal === "Other career" ? customCareer.trim() : goal.trim();
    if (!selected) return;
    try {
      await api.put("/career-goals", { career_goal: selected, career_interests: interests });
      setProfileData((current) => ({ ...current, profile: { ...current?.profile, career_goal: selected, career_interests: interests } }));
      setInterviewRole(selected);
      if (Object.keys(CAREER_CATEGORIES).some((category) => CAREER_CATEGORIES[category].includes(selected))) setResumeTargetRole(selected);
      setCustomCareer("");
      setCareerData((current) => current ? { ...current, target_role: selected } : current);
      setInterviewMediaError("");
    } catch (err) {
      setInterviewMediaError(err.response?.data?.detail || "Could not save your career goal.");
    }
  }

  async function requestInterviewMedia() {
    setInterviewMediaError("");
    if (!navigator.mediaDevices?.getUserMedia) {
      setInterviewMediaError("Camera and microphone access are not available in this browser. You can still use typed answers.");
      return;
    }
    try {
      interviewMediaStream?.getTracks().forEach((track) => track.stop());
      const stream = await navigator.mediaDevices.getUserMedia({ video: interviewCameraEnabled, audio: interviewMicEnabled });
      setInterviewMediaStream(stream);
    } catch {
      setInterviewMediaError("Permission was denied or media is unavailable. The interview remains available with typed answers.");
      setInterviewCameraEnabled(false);
      setInterviewMicEnabled(false);
    }
  }

  function startSpeechAnswer(questionIndex) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const hasGrantedMic = interviewMediaStream?.getAudioTracks().some((track) => track.readyState === "live");
    if (!interviewMicEnabled || !hasGrantedMic) {
      setInterviewMediaError("Enable the optional microphone and grant permission before using voice answers.");
      return;
    }
    if (!SpeechRecognition) {
      setSpeechStatus("Speech recognition is not supported in this browser. You can type your answer instead.");
      return;
    }
    recognitionRef.current?.stop();
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = navigator.language || "en-US";
    latestTranscriptRef.current = "";
    speechStartedAtRef.current = Date.now();
    recognition.onstart = () => {
      setActiveSpeechIndex(questionIndex);
      setSpeechInterim("");
      setSpeechStatus("Listening. Your browser's speech recognition will transcribe your answer; review the transcript before submitting.");
    };
    recognition.onresult = (event) => {
      let finalText = "";
      let interimText = "";
      for (let i = 0; i < event.results.length; i += 1) {
        const phrase = event.results[i][0]?.transcript || "";
        if (event.results[i].isFinal) finalText += `${phrase} `;
        else interimText += phrase;
      }
      const transcript = finalText.trim();
      latestTranscriptRef.current = transcript;
      setSpeechInterim(interimText);
      if (transcript) {
        setAnswers((current) => current.map((value, index) => index === questionIndex ? transcript : value));
        setAnswerModes((current) => current.map((mode, index) => index === questionIndex ? "spoken" : mode));
      }
    };
    recognition.onerror = (event) => {
      setSpeechStatus(event.error === "not-allowed" ? "Microphone permission was denied. You can continue by typing." : `Speech recognition stopped (${event.error}). Review any transcript or type your answer.`);
      setActiveSpeechIndex(null);
    };
    recognition.onend = () => {
      setActiveSpeechIndex(null);
      setSpeechInterim("");
      const transcript = latestTranscriptRef.current;
      if (transcript) {
        const words = transcript.match(/\b[\w+#.-]+\b/g) || [];
        const fillerCount = (transcript.match(/\b(um+|uh+|erm+)\b/gi) || []).length;
        const duration = Math.max(1, (Date.now() - speechStartedAtRef.current) / 1000);
        const metrics = { duration_seconds: duration, word_count: words.length, filler_count: fillerCount };
        setSpeechMetrics((current) => current.map((value, index) => index === questionIndex ? metrics : value));
        setSpeechStatus("Transcript ready. Speech pace and filler count are descriptive only; they do not reduce your score.");
      }
      recognitionRef.current = null;
    };
    recognitionRef.current = recognition;
    try {
      recognition.start();
      setInterviewMediaError("");
    } catch {
      setSpeechStatus("Could not start speech recognition. Try again or type your answer.");
      setActiveSpeechIndex(null);
    }
  }

  function stopSpeechAnswer() {
    recognitionRef.current?.stop();
  }

  function inspectCameraLighting() {
    const video = interviewVideoRef.current;
    if (!video || video.readyState < 2 || !video.videoWidth || !video.videoHeight) {
      setInterviewMediaError("Start the optional camera preview before checking lighting.");
      return;
    }
    const canvas = document.createElement("canvas");
    canvas.width = 64;
    canvas.height = 48;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    if (!context) {
      setInterviewMediaError("This browser could not analyze the local camera preview.");
      return;
    }
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    const pixels = context.getImageData(0, 0, canvas.width, canvas.height).data;
    let total = 0;
    for (let i = 0; i < pixels.length; i += 4) total += 0.2126 * pixels[i] + 0.7152 * pixels[i + 1] + 0.0722 * pixels[i + 2];
    const brightness = Math.round(total / (pixels.length / 4));
    const label = brightness < 65 ? "Low light" : brightness < 105 ? "Dim" : brightness <= 205 ? "Adequate light" : "Very bright";
    const advice = brightness < 105 ? "Try adding a light in front of you." : brightness > 205 ? "Reduce bright light behind or directly facing the camera." : "Lighting looks suitable for a video call.";
    setVideoFeedback({ brightness, label, advice });
    setInterviewMediaError("");
  }
  function releaseInterviewMedia() {
    recognitionRef.current?.stop();
    recognitionRef.current = null;
    setActiveSpeechIndex(null);
    interviewMediaStream?.getTracks().forEach((track) => track.stop());
    setInterviewMediaStream(null);
    setInterviewCameraEnabled(false);
    setInterviewMicEnabled(false);
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col justify-between p-6">
        <div className="max-w-6xl w-full mx-auto flex justify-between items-center">
          <div className="flex items-center gap-2 font-bold text-xl text-indigo-600 dark:text-indigo-400">
            <GraduationCap className="w-7 h-7" /> EduAdda
          </div>
          <button
            onClick={() => setDark(!dark)}
            className="p-2 rounded-lg border border-slate-300 dark:border-slate-700"
            aria-label="Toggle theme"
          >
            {dark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </button>
        </div>

        <div className="max-w-5xl w-full mx-auto grid md:grid-cols-2 gap-8 items-center my-8">
          <div>
            <span className="px-3 py-1 text-xs font-semibold rounded-full bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
              AI Education & Career Intelligence
            </span>
            <h1 className="text-4xl font-extrabold mt-4 leading-tight">
              Smarter academics, ATS resume insights & placement readiness.
            </h1>
            <p className="mt-4 text-slate-600 dark:text-slate-400">
              Built for Students, Institutions, and Admins with AI Admission Guidance, Performance Prediction,
              Career Roadmaps, and Mock Interviews.
            </p>
            <div className="mt-6 text-xs text-slate-500 space-y-1">
              <p>Demo Student: <b>student@gmail.com</b> / <b>Student@123</b></p>
              <p>Demo Institution: <b>institution@gmail.com</b> / <b>Inst@123</b></p>
              <p>Demo Admin: <b>admin@gmail.com</b> / <b>Admin@123</b></p>
            </div>
          </div>

          <form onSubmit={handleAuth} className="bg-white dark:bg-slate-900 p-6 rounded-2xl shadow border border-slate-200 dark:border-slate-800 space-y-4">
            <div className="flex gap-2">
              <button type="button" onClick={() => setAuthMode("login")} className={`flex-1 py-2 rounded-lg font-medium ${authMode === "login" ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-slate-800"}`}>
                Sign In
              </button>
              <button type="button" onClick={() => setAuthMode("register")} className={`flex-1 py-2 rounded-lg font-medium ${authMode === "register" ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-slate-800"}`}>
                Register
              </button>
            </div>

            {authMode === "register" && (
              <>
                <input className="w-full p-2.5 rounded-lg border dark:bg-slate-800 dark:border-slate-700" placeholder="Full Name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
                <select className="w-full p-2.5 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                  <option value="student">Student</option>
                  <option value="institution">Institution</option>
                  <option value="admin">Admin</option>
                </select>
              </>
            )}

            <input type="email" className="w-full p-2.5 rounded-lg border dark:bg-slate-800 dark:border-slate-700" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
            <input type="password" className="w-full p-2.5 rounded-lg border dark:bg-slate-800 dark:border-slate-700" placeholder="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
            {error && <p className="text-sm text-rose-500">{error}</p>}
            <button type="submit" className="w-full py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold">
              {authMode === "login" ? "Continue to EduAdda" : "Create Account"}
            </button>
          </form>
        </div>

        <footer className="text-center text-xs text-slate-500">EduAdda Platform â€¢ FastAPI + SQLite + React</footer>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex">
      <aside className="w-14 shrink-0 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 p-2 sm:w-64 sm:p-4 flex flex-col justify-between">
        <div>
          <div className="flex items-center gap-2 font-bold text-lg text-indigo-600 dark:text-indigo-400 px-2 mb-6">
            <GraduationCap className="w-6 h-6 shrink-0" /><span className="hidden sm:inline">EduAdda</span>
          </div>
          <nav className="space-y-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.id}
                  to={`/${item.id}`}
                  className={({ isActive }) => `w-full flex items-center justify-center gap-3 px-1 py-2.5 rounded-lg text-sm font-medium transition-colors sm:justify-start sm:px-3 ${
                    isActive ? "bg-indigo-600 text-white shadow-sm" : "hover:bg-slate-100 dark:hover:bg-slate-800"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" /><span className="hidden sm:inline">{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        <div className="border-t border-slate-200 dark:border-slate-800 pt-4 space-y-2">
          <div className="px-2 text-xs">
            <p className="hidden font-semibold sm:block">{user.full_name}</p>
            <p className="hidden text-slate-500 uppercase sm:block">{user.role}</p>
          </div>
          <div className="flex gap-2">
            <button onClick={() => setDark(!dark)} className="flex-1 py-2 rounded-lg border border-slate-300 dark:border-slate-700 flex justify-center">
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            <button onClick={logout} className="flex-1 py-2 rounded-lg bg-rose-600 text-white flex justify-center items-center gap-1 text-xs font-medium">
              <LogOut className="w-4 h-4" /><span className="hidden sm:inline">Exit</span>
            </button>
          </div>
        </div>
      </aside>

      <main className="min-w-0 flex-1 p-4 sm:p-6 overflow-y-auto max-w-6xl mx-auto space-y-6">
        <RouteContent>
        {activeTab === "overview" && (
          <div className="space-y-8 pb-8">
            <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-700 via-indigo-600 to-violet-600 px-6 py-10 text-white shadow-xl sm:px-10 sm:py-14">
              <div className="absolute -right-12 -top-20 h-64 w-64 rounded-full bg-white/10 blur-2xl" />
              <div className="absolute -bottom-24 right-1/3 h-56 w-56 rounded-full bg-cyan-300/10 blur-2xl" />
              <div className="relative max-w-3xl animate-[fadeIn_.5s_ease-out]">
                <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-semibold tracking-wide"><GraduationCap className="h-4 w-4" /> YOUR EDUCATION AND CAREER, IN ONE PLACE</span>
                <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">Welcome to EduAdda!</h1>
                <p className="mt-4 max-w-2xl text-base leading-7 text-indigo-100 sm:text-lg">Your all-in-one AI-powered platform for education, learning, and career development.</p>
                <p className="mt-7 inline-block rounded-xl border border-white/20 bg-slate-950/10 px-4 py-3 text-sm font-semibold tracking-wide sm:text-base">Learn Smarter. Build Skills. Shape Your Future.</p>
              </div>
            </section>

            <section className="grid gap-5 lg:grid-cols-[1.35fr_.65fr]">
              <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 sm:p-8">
                <p className="text-xs font-bold uppercase tracking-[.18em] text-indigo-600 dark:text-indigo-400">About EduAdda</p>
                <h2 className="mt-2 text-2xl font-bold tracking-tight">Guidance for every step of your journey</h2>
                <p className="mt-4 leading-7 text-slate-600 dark:text-slate-300">EduAdda is an AI-powered education and career intelligence platform designed to guide students throughout their academic and professional journey.</p>
                <p className="mt-3 leading-7 text-slate-600 dark:text-slate-300">It brings intelligent admission assistance, smart student management, academic performance prediction, AI-powered resume analysis, personalized career recommendations, learning roadmaps, and mock interview preparation into one unified platform.</p>
                <p className="mt-3 leading-7 text-slate-600 dark:text-slate-300">Our mission is to bridge the gap between education and employment by helping students identify their strengths, improve their skills, explore career opportunities, and become industry-ready.</p>
              </article>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-1">
                <article className="rounded-2xl border border-indigo-100 bg-indigo-50 p-6 dark:border-indigo-900/60 dark:bg-indigo-950/40"><div className="mb-3 flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white"><Compass className="h-5 w-5" /></div><p className="text-xs font-bold uppercase tracking-[.16em] text-indigo-600 dark:text-indigo-300">Our Mission</p><p className="mt-2 text-sm leading-6 text-slate-700 dark:text-slate-200">To empower students with intelligent tools, personalized guidance, and career-focused learning opportunities.</p></article>
                <article className="rounded-2xl border border-cyan-100 bg-cyan-50 p-6 dark:border-cyan-900/60 dark:bg-cyan-950/30"><div className="mb-3 flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-600 text-white"><TrendingUp className="h-5 w-5" /></div><p className="text-xs font-bold uppercase tracking-[.16em] text-cyan-700 dark:text-cyan-300">Our Vision</p><p className="mt-2 text-sm leading-6 text-slate-700 dark:text-slate-200">To make quality education guidance and career development more accessible through AI-powered technology.</p></article>
              </div>
            </section>

            <section>
              <div className="mb-5 flex flex-wrap items-end justify-between gap-3"><div><p className="text-xs font-bold uppercase tracking-[.18em] text-indigo-600 dark:text-indigo-400">Explore the platform</p><h2 className="mt-1 text-2xl font-bold tracking-tight">Our Key Features</h2></div><p className="max-w-md text-sm text-slate-500">Tools to help you make informed choices, build skills, and prepare for what comes next.</p></div>
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {FEATURE_ITEMS.map((feature) => { const FeatureIcon = feature.icon; return <button key={feature.title} type="button" onClick={() => navigate(`/${feature.route}`)} className="group rounded-2xl border border-slate-200 bg-white p-5 text-left shadow-sm transition duration-200 hover:-translate-y-1 hover:border-indigo-300 hover:shadow-lg dark:border-slate-800 dark:bg-slate-900 dark:hover:border-indigo-700"><span className={`mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br ${feature.color} text-white shadow-sm transition-transform group-hover:scale-105`}><FeatureIcon className="h-5 w-5" /></span><span className="block font-semibold">{feature.title}</span><span className="mt-2 block text-sm leading-6 text-slate-500 dark:text-slate-400">{feature.description}</span><span className="mt-4 inline-flex items-center text-xs font-semibold text-indigo-600 dark:text-indigo-400">Open feature</span></button>; })}
              </div>
            </section>
            <footer className="rounded-2xl bg-slate-900 px-6 py-5 text-center text-sm font-semibold tracking-wide text-white dark:bg-slate-800">Learn Smarter. Build Skills. Shape Your Future.</footer>
          </div>
        )}

        {activeTab === "dashboard" && (
          <div className="space-y-4">
            <section className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"><p className="text-xs text-slate-500">Attendance</p><p className="text-2xl font-bold mt-1">{profileData?.profile?.attendance_pct ?? 0}%</p></section>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2"><div className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"><p className="text-xs text-slate-500">ML Predicted Score</p><p className="mt-1 text-2xl font-bold">{perfData?.predicted_score ?? "—"}%</p></div><div className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"><p className="text-xs text-slate-500">Career Goal</p><p className="mt-1 text-lg font-bold">{profileData?.profile?.career_goal || "Not selected"}</p></div></div>
            <section className="space-y-3 rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"><div><h2 className="text-lg font-bold">What's your career goal?</h2><p className="text-sm text-slate-500">Choose a primary goal and any other paths you may want to explore. You can change these later.</p></div><div className="flex flex-wrap gap-2"><select aria-label="Career category" value={careerCategory} onChange={(e) => setCareerCategory(e.target.value)} className="rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800"><option>IT</option><option>Non-IT</option></select><input value={careerSearch} onChange={(e) => setCareerSearch(e.target.value)} placeholder="Search careers" className="min-w-40 flex-1 rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800" /></div><div className="flex flex-wrap gap-2">{CAREER_CATEGORIES[careerCategory].filter((role) => role.toLowerCase().includes(careerSearch.toLowerCase())).map((role) => <button key={role} type="button" onClick={() => saveCareerGoal(role)} className={`rounded-full border px-3 py-1.5 text-sm ${profileData?.profile?.career_goal === role ? "border-indigo-600 bg-indigo-600 text-white" : "border-slate-300 dark:border-slate-700"}`}>{role}</button>)}<button type="button" onClick={() => document.getElementById("career-custom-title")?.focus()} className="rounded-full border border-slate-300 px-3 py-1.5 text-sm dark:border-slate-700">Other career</button></div><div className="flex flex-wrap gap-2"><input id="career-custom-title" value={customCareer} onChange={(e) => setCustomCareer(e.target.value)} placeholder="Custom job title" className="min-w-48 flex-1 rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800" /><button type="button" onClick={() => saveCareerGoal(customCareer)} className="rounded-lg bg-indigo-600 px-4 py-2 text-white">Save primary goal</button></div><label className="block text-xs font-medium text-slate-500">Career interests (Ctrl/Cmd-click to select multiple)<select multiple value={careerInterests} onChange={(e) => setCareerInterests(Array.from(e.target.selectedOptions, (o) => o.value))} className="mt-1 block min-h-24 w-full rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800">{Object.values(CAREER_CATEGORIES).flat().filter((role, idx, all) => all.indexOf(role) === idx).map((role) => <option key={role} value={role}>{role}</option>)}</select></label><button type="button" onClick={() => saveCareerGoal(profileData?.profile?.career_goal || customCareer, careerInterests)} disabled={!profileData?.profile?.career_goal && !customCareer} className="rounded-lg border border-indigo-300 px-3 py-2 text-sm text-indigo-700 disabled:opacity-50 dark:text-indigo-300">Save interests</button></section>
          </div>
        )}
        {activeTab === "admissions" && (
          <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-xl font-bold">Explore admission programs</h2>
            <p className="text-sm text-slate-500">Browse available listings. Open the Admission Assistant from the bottom right to ask about course options, fees, and eligibility.</p>
            <div className="grid gap-3 pt-2 md:grid-cols-3">{programs.map((program) => <article key={program.id} className="rounded-lg border border-slate-200 p-4 dark:border-slate-800"><p className="font-semibold">{program.program_name}</p><p className="text-xs text-slate-500">{program.college_name}</p><p className="mt-2 text-sm">Fee: Rs {program.annual_fee} · Min: {program.min_percentage}%</p><p className="mt-1 text-xs text-indigo-500">Deadline: {program.deadline}</p></article>)}{programs.length === 0 && <p className="text-sm text-slate-500">No institution-specific program listings have been added yet.</p>}</div>
            <section className="space-y-3 border-t border-slate-200 pt-4 dark:border-slate-800"><h3 className="font-semibold">Course options to explore</h3><p className="text-xs text-slate-500">College availability, fees, and deadlines appear above when institution listings are configured.</p><div className="flex flex-wrap gap-2">{admissionCourses.map((course) => <span key={course} className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs text-indigo-800 dark:border-indigo-900 dark:bg-indigo-950/50 dark:text-indigo-200">{course}</span>)}</div></section>
            {user.role === "admin" && <section className="space-y-3 border-t border-slate-200 pt-4 dark:border-slate-800"><div><h3 className="font-semibold">Reference documents</h3><p className="text-xs text-slate-500">Upload authoritative notices, prospectuses, or fee sheets for the assistant.</p></div><form onSubmit={uploadAdmissionKnowledge} className="grid gap-2 md:grid-cols-2"><input required placeholder="Document title" value={knowledgeForm.title} onChange={(e) => setKnowledgeForm({ ...knowledgeForm, title: e.target.value })} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" /><input placeholder="Institution" value={knowledgeForm.institution} onChange={(e) => setKnowledgeForm({ ...knowledgeForm, institution: e.target.value })} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" /><select value={knowledgeForm.category} onChange={(e) => setKnowledgeForm({ ...knowledgeForm, category: e.target.value })} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800"><option value="admission">Admission / eligibility</option><option value="fees">Fees</option><option value="scholarships">Scholarships</option><option value="placements">Placements</option><option value="campus">Campus / facilities</option><option value="academics">Academic regulations</option></select><input placeholder="Academic year" value={knowledgeForm.academic_year} onChange={(e) => setKnowledgeForm({ ...knowledgeForm, academic_year: e.target.value })} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" /><input type="url" placeholder="Official source URL (optional)" value={knowledgeForm.source_url} onChange={(e) => setKnowledgeForm({ ...knowledgeForm, source_url: e.target.value })} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800 md:col-span-2" /><input required type="file" accept=".pdf,.docx,.txt" onChange={(e) => setKnowledgeFile(e.target.files?.[0] || null)} className="rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800 md:col-span-2" /><button disabled={knowledgeBusy || !knowledgeFile} className="w-fit rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50">{knowledgeBusy ? "Adding document..." : "Add to knowledge base"}</button>{knowledgeStatus && <p role="status" className="self-center text-sm">{knowledgeStatus}</p>}</form><div className="space-y-2">{admissionKnowledge.map((doc) => <div key={doc.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-700"><div><b>{doc.title}</b><p className="text-xs text-slate-500">{[doc.institution, doc.academic_year, doc.category, doc.filename].filter(Boolean).join(" · ")}</p></div><button type="button" onClick={() => removeAdmissionKnowledge(doc.id)} className="text-xs text-rose-600 underline">Remove</button></div>)}</div></section>}
          </div>
        )}
        {activeTab === "performance" && perfData && (
          <div className="bg-white dark:bg-slate-900 p-6 rounded-xl border border-slate-200 dark:border-slate-800 space-y-4">
            <h2 className="text-xl font-bold">Student Performance Prediction ({perfData.engine})</h2>
            <p className="text-sm">Predicted Next Score: <b>{perfData.predicted_score}%</b> | Current Average: <b>{perfData.average_score}%</b></p>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={perfData.chart_data || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="subject" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <ul className="list-disc pl-5 text-sm space-y-1">
              {(perfData.recommendations || []).map((tip, i) => <li key={i}>{tip}</li>)}
            </ul>
          </div>
        )}

        {activeTab === "resume" && (
          <div className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <div>
              <h2 className="text-xl font-bold">Resume Analyzer & ATS Checker</h2>
              <p className="mt-1 text-sm text-slate-500">Upload a text-based PDF or DOCX, choose a target role, and get a transparent estimated ATS-style report. Your original file is not stored.</p>
            </div>
            <form onSubmit={runResumeAnalysis} className="space-y-4">
              <div
                onDragEnter={(e) => { e.preventDefault(); setResumeDragging(true); }}
                onDragOver={(e) => e.preventDefault()}
                onDragLeave={(e) => { e.preventDefault(); setResumeDragging(false); }}
                onDrop={(e) => { e.preventDefault(); setResumeDragging(false); acceptResumeFile(e.dataTransfer.files?.[0]); }}
                className={`rounded-xl border-2 border-dashed p-6 text-center ${resumeDragging ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950/30" : "border-slate-300 dark:border-slate-700"}`}
              >
                <UploadCloud className="mx-auto h-8 w-8 text-indigo-500" />
                <p className="mt-2 font-medium">Drag and drop your resume here</p>
                <p className="text-xs text-slate-500">PDF or DOCX, up to 10 MB</p>
                <label htmlFor="resume-file" className="mt-3 inline-block cursor-pointer rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">Browse files</label>
                <input id="resume-file" type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" className="sr-only" onChange={(e) => { acceptResumeFile(e.target.files?.[0]); e.target.value = ""; }} />
              </div>
              {resumeFile && <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-100 p-3 text-sm dark:bg-slate-800"><span><b>{resumeFile.name}</b><span className="ml-2 text-slate-500">{formatFileSize(resumeFile.size)}</span></span><button type="button" className="text-indigo-600 underline" onClick={() => { setResumeFile(null); setResumeProgress(0); }}>Remove / replace</button></div>}
              <div className="grid gap-3 md:grid-cols-2">
                <label className="text-sm font-medium">Target job role
                  <select value={resumeTargetRole} onChange={(e) => setResumeTargetRole(e.target.value)} className="mt-1 block w-full rounded-lg border p-2.5 dark:border-slate-700 dark:bg-slate-800">
                    <option value="">Choose a role (optional)</option>{Object.values(CAREER_CATEGORIES).flat().filter((role, idx, roles) => roles.indexOf(role) === idx).map((role) => <option key={role} value={role}>{role}</option>)}
                  </select>
                </label>
                <label className="text-sm font-medium">Optional job description
                  <textarea rows={2} className="mt-1 block w-full rounded-lg border p-2.5 dark:border-slate-700 dark:bg-slate-800" value={jdText} onChange={(e) => setJdText(e.target.value)} placeholder="Paste a job description to tailor keyword scoring..." />
                </label>
              </div>
              {resumeBusy && <div role="status" className="space-y-1"><div className="h-2 overflow-hidden rounded bg-slate-200 dark:bg-slate-700"><div className="h-full bg-indigo-600 transition-all" style={{ width: `${Math.max(resumeProgress, 4)}%` }} /></div><p className="text-xs text-slate-500">Uploading and analyzing: {resumeProgress}%</p></div>}
              {resumeError && <p role="alert" className="text-sm text-rose-500">{resumeError}</p>}
              <button disabled={resumeBusy || !resumeFile} className="rounded-lg bg-indigo-600 px-4 py-2.5 font-medium text-white disabled:opacity-50">{resumeBusy ? "Analyzing resume..." : "Analyze Resume"}</button>
            </form>

            {resumeResult && <section className="space-y-4 border-t border-slate-200 pt-5 dark:border-slate-800">
              <div className="flex flex-wrap items-center gap-5">
                <div className="flex h-24 w-24 flex-col items-center justify-center rounded-full border-[6px] border-indigo-500"><span className="text-2xl font-bold">{resumeResult.ats_score ?? 0}</span><span className="text-[10px] text-slate-500">/ 100</span></div>
                <div className="min-w-0 flex-1"><h3 className="text-lg font-semibold">ATS-style compatibility</h3><p className="text-sm text-slate-500">{resumeResult.filename} ? Target: {resumeResult.target_role} ? {resumeResult.extraction_status || "parsed"}</p><p className="mt-1 text-xs text-slate-500">{resumeResult.scoring_note || "Estimated ATS-style score, not a score from an employer's ATS."}</p></div>
              </div>
              <div className="grid gap-2 md:grid-cols-2">{Object.entries(resumeResult.score_breakdown || {}).map(([key, item]) => <div key={key} className="rounded-lg bg-slate-50 p-3 dark:bg-slate-800"><div className="flex justify-between text-xs"><span className="capitalize">{key.replaceAll("_", " ")}</span><b>{item.score}/{item.out_of}</b></div><div className="mt-2 h-1.5 rounded bg-slate-200 dark:bg-slate-700"><div className="h-full rounded bg-indigo-500" style={{ width: `${(item.score / item.out_of) * 100}%` }} /></div></div>)}</div>
              <div className="grid gap-4 md:grid-cols-2">
                <div><h4 className="font-semibold">Skills & keywords</h4><p className="mt-1 text-sm"><b>Detected:</b> {(resumeResult.parsed_data?.technical_skills || resumeResult.matched_skills || []).join(", ") || "None detected"}</p><p className="mt-1 text-sm"><b>Matched:</b> {(resumeResult.matched_skills || []).join(", ") || "No target keywords matched"}</p><p className="mt-1 text-sm"><b>Missing:</b> {(resumeResult.missing_skills || []).join(", ") || "No target-role skills missing"}</p><p className="mt-1 text-xs text-slate-500">Add a skill only if you can support it with real experience.</p></div>
                <div><h4 className="font-semibold">Resume structure</h4><p className="mt-1 text-sm"><b>Strong sections:</b> {(resumeResult.strong_sections || []).join(", ") || "No standard sections detected"}</p><p className="mt-1 text-sm"><b>Consider adding:</b> {(resumeResult.weak_sections || []).join(", ") || "No missing standard sections detected"}</p><ul className="mt-1 list-disc pl-5 text-sm">{(resumeResult.formatting_issues || []).map((issue, i) => <li key={i}>{issue}</li>)}</ul></div>
              </div>
              <details className="rounded-lg border border-slate-200 p-3 dark:border-slate-700"><summary className="cursor-pointer font-semibold">Extracted resume information</summary><div className="mt-3 grid gap-x-4 gap-y-2 text-sm sm:grid-cols-2">{[["Name", "full_name"], ["Email", "email"], ["Phone", "phone"], ["Location", "location"], ["Qualifications", "qualifications"], ["College / university", "institutions"], ["Education details", "education"], ["Graduation year", "graduation_year"], ["Summary", "professional_summary"], ["Certifications", "certifications"], ["Projects", "projects"], ["Experience / internships", "experience_and_internships"], ["Achievements", "achievements"]].map(([label, key]) => <p key={key}><b>{label}:</b> {Array.isArray(resumeResult.parsed_data?.[key]) ? (resumeResult.parsed_data[key].join("; ") || "Unavailable") : (resumeResult.parsed_data?.[key] || "Unavailable")}</p>)}</div></details>
              <div><h4 className="font-semibold">Actionable recommendations</h4><ul className="mt-1 list-disc space-y-1 pl-5 text-sm">{(resumeResult.recommendations || resumeResult.feedback || []).map((item, i) => <li key={i}>{item}</li>)}</ul></div>
              <div className="space-y-2"><label className="flex items-start gap-2 text-xs text-slate-500"><input type="checkbox" checked={resumeImproveConsent} onChange={(e) => setResumeImproveConsent(e.target.checked)} /><span>If an AI provider is configured, I consent to send extracted resume text to it to draft edits. Otherwise, EduAdda returns local templates. Review all suggestions; they must not add facts that are not true.</span></label><button type="button" onClick={requestResumeImprovements} disabled={resumeImproveBusy} className="rounded-lg border border-indigo-500 px-3 py-2 text-sm font-medium text-indigo-600 disabled:opacity-50">{resumeImproveBusy ? "Preparing suggestions..." : "Suggest resume improvements"}</button>{resumeImprovement && <div className="rounded-lg bg-indigo-50 p-4 text-sm dark:bg-indigo-950/40"><p className="mb-2 text-xs text-slate-500">{resumeImprovement.note || "Review every suggested edit and keep only statements that are accurate."}</p>{Array.isArray(resumeImprovement.suggested_changes) ? resumeImprovement.suggested_changes.map((item, i) => <div key={i} className="mb-3"><b>{item.title}</b><p>{item.reason || item.summary_suggestion}</p>{item.replacement && <pre className="mt-1 whitespace-pre-wrap rounded bg-white p-2 font-sans text-xs dark:bg-slate-900">{item.replacement}</pre>}</div>) : typeof resumeImprovement.suggested_changes === "object" && resumeImprovement.suggested_changes ? Object.entries(resumeImprovement.suggested_changes).map(([label, value]) => <div key={label} className="my-2"><b className="capitalize">{label.replaceAll("_", " ")}</b>{Array.isArray(value) ? <ul className="list-disc pl-5">{value.map((item, i) => <li key={i}>{item}</li>)}</ul> : <p>{String(value)}</p>}</div>) : <pre className="whitespace-pre-wrap font-sans">{resumeImprovement.suggested_changes}</pre>}</div>}</div>
              {resumeCompare && <div className="rounded-lg border border-emerald-300 bg-emerald-50 p-3 text-sm dark:border-emerald-900 dark:bg-emerald-950/30"><b>Compared with {resumeCompare.previous.filename}:</b> ATS-style score {resumeCompare.score_change > 0 ? "increased" : resumeCompare.score_change < 0 ? "changed" : "stayed the same"} by {Math.abs(resumeCompare.score_change)} points. Skills newly detected: {resumeCompare.skills_added.join(", ") || "none"}.</div>}
              {resumeHistory.length > 1 && <p className="text-xs text-slate-500">Saved analyses for this account: {resumeHistory.length}. Upload an updated resume to compare it with this report.</p>}
            </section>}
          </div>
        )}

        {(activeTab === "career" || activeTab === "learning") && careerData && (
          <div className="bg-white dark:bg-slate-900 p-6 rounded-xl border border-slate-200 dark:border-slate-800 space-y-4">
            <h2 className="text-xl font-bold">{activeTab === "career" ? "Career recommendations" : "Personalized career roadmap"}</h2>
            {roadmapError && <p role="alert" className="text-sm text-rose-500">{roadmapError}</p>}
            {activeTab === "career" && <>
              <p className="text-sm text-slate-500">{careerData.source === "latest_uploaded_resume" ? `Based on ${careerData.resume_filename} and your profile.` : "Upload a resume in AI Resume ATS to personalize recommendations from detected skills."} Selected goal: {careerData.target_role || "none"}. Career matches are guidance, not employment guarantees.</p>
              <div className="flex flex-wrap items-end gap-2"><label className="text-sm font-medium">Roadmap target role<select value={roadmapData?.target_role || resumeTargetRole} onChange={(e) => generateRoadmap(e.target.value)} className="mt-1 block rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800"><option value="">Choose a role (optional)</option>{Object.values(CAREER_CATEGORIES).flat().filter((role, idx, roles) => roles.indexOf(role) === idx).map((role) => <option key={role} value={role}>{role}</option>)}</select></label>{roadmapBusy && <span className="text-xs text-slate-500">Generating roadmap...</span>}</div>
              <div className="grid gap-3 md:grid-cols-2">{(careerData.recommendations || []).slice(0, 4).map((item) => <div key={item.role} className="space-y-2 rounded-lg border border-slate-200 p-4 dark:border-slate-800"><div className="flex justify-between gap-2 font-semibold"><span>{item.role}</span><span>{item.match_score}% match</span></div><p className="text-xs text-slate-500">{item.why_recommended}</p><p className="text-sm"><b>Matched:</b> {(item.matched_skills || []).join(", ") || "No matching skills detected yet"}</p><p className="text-sm"><b>Gaps:</b> {(item.skill_gaps || []).join(", ") || "None detected"}</p><p className="text-xs text-slate-500"><b>Projects:</b> {(item.suggested_projects || []).join("; ")}</p></div>)}</div>
            </>}
            {activeTab === "learning" && roadmapData && <>
              <div className="flex items-center justify-between"><p><b>{roadmapData.target_role}</b> roadmap</p><p className="font-semibold">{roadmapData.completion_percentage}% complete</p></div>
              <div className="h-2 rounded bg-slate-200 dark:bg-slate-700"><div className="h-full rounded bg-emerald-500" style={{ width: `${roadmapData.completion_percentage}%` }} /></div>
              <p className="text-sm text-slate-500">Skill gaps from your resume: {(roadmapData.skill_gaps || []).join(", ") || "No gaps detected"}</p>
              {Object.entries(roadmapData.roadmap || {}).map(([level, topics]) => <section key={level} className="space-y-2"><h3 className="font-semibold capitalize">{level} level</h3>{topics.map((topic) => <label key={topic.id} className="flex cursor-pointer gap-3 rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800"><input type="checkbox" checked={topic.status === "completed"} onChange={() => toggleRoadmapTopic(topic.id)} /><span className="flex-1"><b>{topic.topic}</b><span className="ml-2 text-xs text-slate-500">{topic.estimated_duration}</span><span className="mt-1 block text-xs text-slate-500">{topic.why_important} Resource: {topic.resources?.join(", ")}</span></span></label>)}</section>)}
              <section className="space-y-3 rounded-xl border border-indigo-200 bg-indigo-50/60 p-4 dark:border-indigo-900/60 dark:bg-indigo-950/20">
                <div><h3 className="font-semibold">Important certifications to consider</h3><p className="mt-1 text-sm text-slate-500">These role-focused certification areas are selected for the {roadmapData.target_role} roadmap. Compare the syllabus, provider recognition, cost, and prerequisites before enrolling.</p></div>
                {(roadmapData.certifications || []).length > 0 ? <div className="grid gap-3 sm:grid-cols-2">{roadmapData.certifications.map((certification, index) => <article key={`${certification}-${index}`} className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"><div className="flex items-start gap-3"><span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-indigo-100 text-sm font-bold text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-200">{index + 1}</span><div><h4 className="font-semibold">{certification}</h4><p className="mt-1 text-xs leading-5 text-slate-500">Supports the skills and topics in your {roadmapData.target_role} learning path.</p></div></div></article>)}</div> : <p className="rounded-lg border border-dashed border-slate-300 p-4 text-sm text-slate-500 dark:border-slate-700">No role-specific certifications are listed yet. Focus on the roadmap topics and project practice while recommendations are prepared.</p>}
              </section>
              <section className="space-y-3">
                <div><h3 className="font-semibold">Project suggestions ({(roadmapData.projects || []).length})</h3><p className="text-sm text-slate-500">Build these role-focused projects to practice your roadmap skills and create portfolio evidence. Mark each one complete when you have finished it.</p></div>
                <div className="grid gap-3 md:grid-cols-2">{(roadmapData.projects || []).map((project, index) => <article key={project.id} className="rounded-xl border border-slate-200 p-4 transition-colors hover:border-indigo-300 dark:border-slate-800 dark:hover:border-indigo-700"><label className="flex cursor-pointer gap-3"><input type="checkbox" checked={project.status === "completed"} onChange={() => toggleRoadmapProject(project.id)} className="mt-1" /><span className="space-y-1"><span className="block text-xs font-semibold uppercase tracking-wide text-indigo-600 dark:text-indigo-400">Project {index + 1}</span><span className="block text-sm font-semibold">{project.name}</span><span className="block text-xs leading-5 text-slate-500">Apply concepts from the {roadmapData.target_role} learning path and document your approach, decisions, and results.</span></span></label></article>)}</div>
              </section>
            </>}
            {activeTab === "learning" && !roadmapData && <p className="text-sm text-slate-500">Upload a resume or select a career goal to generate a roadmap.</p>}
          </div>
        )}

        {activeTab === "interview" && (
          <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <div><h2 className="text-xl font-bold">AI Mock Interview</h2><p className="text-sm text-slate-500">Questions are tailored to your selected role, experience and settings. Camera and microphone are optional.</p></div>
            {(!questions.length || interviewEval) && <section className="space-y-4 rounded-xl bg-slate-50 p-4 dark:bg-slate-800/60">
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <label className="text-sm">Job category<select value={interviewCategory} onChange={(e) => { setInterviewCategory(e.target.value); setInterviewRole(""); }} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800"><option>IT</option><option>Non-IT</option></select></label>
                <label className="text-sm">Search job roles<input value={interviewSearch} onChange={(e) => setInterviewSearch(e.target.value)} placeholder="Search or use custom title" className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800" /></label>
                <label className="text-sm">Job role<select value={(CAREER_CATEGORIES[interviewCategory] || []).includes(interviewRole) ? interviewRole : ""} onChange={(e) => setInterviewRole(e.target.value)} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800"><option value="">Select a role</option>{(interviewCategory === "IT" ? [...CAREER_CATEGORIES.IT, "Data Scientist", "DevOps Engineer"] : CAREER_CATEGORIES["Non-IT"]).filter((role, idx, arr) => arr.indexOf(role) === idx && role.toLowerCase().includes(interviewSearch.toLowerCase())).map((role) => <option key={role}>{role}</option>)}</select></label>
                <label className="text-sm">Custom job role<input value={interviewRole && !(CAREER_CATEGORIES[interviewCategory] || []).includes(interviewRole) ? interviewRole : ""} onChange={(e) => setInterviewRole(e.target.value)} placeholder="Enter any job title" className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800" /></label>
                <label className="text-sm">Experience<select value={interviewExperience} onChange={(e) => setInterviewExperience(e.target.value)} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800">{["Fresher", "0-1 year", "1-3 years", "3-5 years", "Experienced"].map((x) => <option key={x}>{x}</option>)}</select></label>
                <label className="text-sm">Interview type<select value={interviewType} onChange={(e) => setInterviewType(e.target.value)} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800">{["HR Interview", "Technical Interview", "Communication Interview", "Behavioral Interview", "Role-Specific Interview", "Full Mock Interview"].map((x) => <option key={x}>{x}</option>)}</select></label>
                <label className="text-sm">Difficulty<select value={interviewDifficulty} onChange={(e) => setInterviewDifficulty(e.target.value)} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800">{["Beginner", "Intermediate", "Advanced"].map((x) => <option key={x}>{x}</option>)}</select></label>
                <label className="text-sm">Questions<select value={interviewQuestionCount} onChange={(e) => setInterviewQuestionCount(Number(e.target.value))} className="mt-1 block w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800">{[5, 10, 15, 20].map((x) => <option key={x} value={x}>{x}</option>)}</select></label>
              </div>
              <section className="space-y-3 rounded-lg border p-3 text-sm dark:border-slate-700"><p className="font-medium">Optional audio and video feedback</p><div className="flex flex-wrap items-center gap-4"><label className="flex items-center gap-2"><input type="checkbox" checked={interviewCameraEnabled} onChange={(e) => { const enabled = e.target.checked; setInterviewCameraEnabled(enabled); if (!enabled) interviewMediaStream?.getVideoTracks().forEach((track) => track.stop()); }} />Enable local camera preview</label><label className="flex items-center gap-2"><input type="checkbox" checked={interviewMicEnabled} onChange={(e) => { const enabled = e.target.checked; setInterviewMicEnabled(enabled); if (!enabled) { recognitionRef.current?.stop(); interviewMediaStream?.getAudioTracks().forEach((track) => track.stop()); } }} />Enable microphone for voice answers</label><button type="button" disabled={!interviewCameraEnabled && !interviewMicEnabled} onClick={requestInterviewMedia} className="rounded-lg border px-3 py-1.5 disabled:opacity-50 dark:border-slate-600">Request permissions</button><button type="button" onClick={releaseInterviewMedia} className="rounded-lg border px-3 py-1.5 dark:border-slate-600">Turn off media</button></div><p className="text-xs leading-5 text-slate-500">Voice answers use your browser's speech recognition and may be processed by its speech service. EduAdda receives and saves only the transcript and basic duration metrics; raw audio and video are not uploaded. Accent, facial appearance, emotion, and personality are not scored.</p></section>
              {interviewMediaStream && <div className="max-w-lg space-y-2">{interviewCameraEnabled && <><video autoPlay muted playsInline ref={(node) => { interviewVideoRef.current = node; if (node && node.srcObject !== interviewMediaStream) node.srcObject = interviewMediaStream; }} className="aspect-video w-full rounded-xl bg-black" /><button type="button" onClick={inspectCameraLighting} className="rounded-lg border px-3 py-1.5 text-xs dark:border-slate-600">Check lighting from local preview</button>{videoFeedback && <p className="rounded-lg bg-slate-100 p-2 text-xs dark:bg-slate-800">Lighting check: <b>{videoFeedback.label}</b> (average frame brightness {videoFeedback.brightness}/255). {videoFeedback.advice} Framing is not automatically assessed; place the camera near eye level and keep yourself centered.</p>}</>}<p className="text-xs text-slate-500">Camera frames are checked locally only when you click the lighting button; no frame is saved or uploaded.</p></div>}
              {speechStatus && <p role="status" aria-live="polite" className="text-xs text-slate-500">{speechStatus}</p>}              {interviewMediaError && <p role="alert" className="text-sm text-rose-500">{interviewMediaError}</p>}
              <button onClick={startInterviewSession} className="rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white">Start Mock Session</button>
            </section>}
            {!!questions.length && !interviewEval && <form onSubmit={submitInterviewAnswers} className="space-y-4">
              <div className="flex items-center justify-between text-sm"><p><b>{interviewRole}</b> · {interviewType} · {interviewDifficulty}</p><p>Progress: {answers.filter((a) => a.trim()).length}/{questions.length} answered</p></div>
              <div className="h-2 overflow-hidden rounded bg-slate-200 dark:bg-slate-700"><div className="h-full rounded bg-indigo-500" style={{ width: `${answers.filter((a) => a.trim()).length / questions.length * 100}%` }} /></div>
              {questions.map((q, idx) => <div key={idx} className="space-y-2 rounded-xl border p-4 dark:border-slate-700"><div className="flex flex-wrap items-start justify-between gap-2"><p className="flex-1 text-sm font-semibold">{idx + 1}. {q}</p><button type="button" disabled={!interviewMicEnabled || !interviewMediaStream?.getAudioTracks().some((track) => track.readyState === "live")} onClick={() => activeSpeechIndex === idx ? stopSpeechAnswer() : startSpeechAnswer(idx)} className="rounded-lg border px-3 py-1.5 text-xs disabled:opacity-50 dark:border-slate-600">{activeSpeechIndex === idx ? "Stop voice answer" : "Answer by voice"}</button></div><textarea required rows={3} aria-label={`Answer ${idx + 1}`} placeholder="Type an answer or use voice input above. Review any transcript before submitting." className="w-full rounded-lg border p-2 dark:border-slate-700 dark:bg-slate-800" value={answers[idx] || ""} onChange={(e) => { const copy = [...answers]; copy[idx] = e.target.value; setAnswers(copy); setAnswerModes((modes) => modes.map((mode, index) => index === idx ? "written" : mode)); setSpeechMetrics((metrics) => metrics.map((metric, index) => index === idx ? {} : metric)); }} />}{activeSpeechIndex === idx && speechInterim && <p aria-live="polite" className="text-xs text-indigo-600 dark:text-indigo-300">Transcribing: {speechInterim}</p>}{answerModes[idx] === "spoken" && <p className="text-xs text-slate-500">Speech transcript. Edit the answer above to switch its assessment to written communication.</p>}{speechMetrics[idx]?.duration_seconds && answerModes[idx] === "spoken" && <p className="text-xs text-slate-500">Speech duration: {Math.round(speechMetrics[idx].duration_seconds)} sec · estimated pace: {Math.round(speechMetrics[idx].word_count * 60 / speechMetrics[idx].duration_seconds)} words/min · transcript fillers: {speechMetrics[idx].filler_count}. Pace and filler counts are informational only.</p>}</div>)}
              <div className="flex flex-wrap gap-2"><button disabled={activeSpeechIndex !== null} className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white disabled:opacity-50">Finish interview and view assessment</button><button type="button" onClick={() => { setQuestions([]); setSessionId(null); releaseInterviewMedia(); }} className="rounded-lg border px-4 py-2 dark:border-slate-700">End interview</button></div>
            </form>}
            {interviewEval && <section className="space-y-4 rounded-xl bg-slate-50 p-4 dark:bg-slate-800/60">
              <div className="flex flex-wrap items-end justify-between gap-3"><div><p className="text-sm text-slate-500">Selected role: {interviewEval.target_role}</p><h3 className="text-2xl font-bold">{interviewEval.overall_score}/100</h3></div><span className="text-sm">Interview assessment</span></div>
              <p className="text-xs text-slate-500">{interviewEval.scoring_note}</p><p className="text-sm text-slate-500">{interviewEval.communication_note}</p>{interviewEval.speech_metrics?.length > 0 && <section className="rounded-lg border p-3 dark:border-slate-700"><h4 className="text-sm font-semibold">Audio-based speaking observations</h4><p className="mt-1 text-xs text-slate-500">Descriptive indicators from spoken transcripts; speaking pace is not treated as communication quality.</p><div className="mt-2 grid gap-2 sm:grid-cols-2">{interviewEval.speech_metrics.map((metric) => <p key={metric.question_index} className="rounded-lg bg-white p-2 text-xs dark:bg-slate-900">Question {metric.question_index + 1}: {metric.duration_seconds}s · estimated {metric.estimated_words_per_minute} words/min · {metric.filler_count} recognized filler words</p>)}</div></section>}{interviewEval.video_feedback && <section className="rounded-lg border p-3 text-sm dark:border-slate-700"><h4 className="font-semibold">Local video lighting feedback</h4><p className="mt-1">{interviewEval.video_feedback.label} · average frame brightness {interviewEval.video_feedback.brightness}/255. {interviewEval.video_feedback.advice}</p><p className="mt-1 text-xs text-slate-500">Only lighting was measured from a local preview frame. Framing, face visibility, and appearance were not analyzed.</p></section>}
              <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">{Object.entries(interviewEval.category_scores || {}).map(([key, score]) => <div key={key} className="rounded-lg border p-3 text-sm dark:border-slate-700"><p className="capitalize">{key.replaceAll("_", " ")}</p><b>{typeof score === "number" ? `${score}/100` : score}</b></div>)}</div>
              {interviewEval.question_evaluations?.map((qe, idx) => <article key={idx} className="space-y-2 rounded-lg border p-3 text-sm dark:border-slate-700"><p className="font-semibold">{idx + 1}. {qe.question}</p><p>{qe.feedback}</p>{qe.missing_points?.length > 0 && <p><b>To improve:</b> {qe.missing_points.join(" ")}</p>}<p><b>Stronger response guidance:</b> {qe.stronger_answer_guidance}</p>{qe.follow_up_question && <p><b>Practice follow-up:</b> {qe.follow_up_question}</p>}</article>)}
              <button type="button" onClick={() => { setQuestions([]); setInterviewEval(null); setSessionId(null); releaseInterviewMedia(); }} className="rounded-lg bg-indigo-600 px-4 py-2 text-white">Practice again</button>
            </section>}
          </div>
        )}
        </RouteContent>
      </main>
      <div className="fixed bottom-5 right-5 z-50">
        {admissionChatOpen && (
          <section className="mb-3 flex h-[min(42rem,calc(100dvh-7rem))] w-[min(26rem,calc(100vw-2rem))] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-700 dark:bg-slate-900" aria-label="EduAdda AI Admission Assistant">
            <div className="flex items-center justify-between bg-indigo-600 px-4 py-3 text-white">
              <div className="flex items-center gap-2"><GraduationCap className="h-6 w-6" /><div><h2 className="font-semibold">EduAdda Admission AI</h2><p className="text-xs text-indigo-100">Courses - admissions - careers</p></div></div>
              <div className="flex items-center gap-1">
                <button type="button" onClick={() => setAdmissionMessages([])} className="rounded-lg p-2 hover:bg-indigo-700" aria-label="Clear chat" title="Clear chat"><Trash2 className="h-4 w-4" /></button>
                <button type="button" onClick={() => setAdmissionChatOpen(false)} className="rounded-lg p-2 hover:bg-indigo-700" aria-label="Close assistant"><X className="h-5 w-5" /></button>
              </div>
            </div>
            <div className="flex-1 space-y-3 overflow-y-auto p-4 text-sm">
              {admissionMessages.length === 0 ? <>
                <p className="rounded-xl bg-slate-100 p-3 dark:bg-slate-800">Welcome to EduAdda Admission Assistant! Ask about courses, eligibility, applications, fees, scholarships, placements, or career options. I'll flag details that need confirmation from an official source.</p>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">Search course options
                  <input value={courseSearch} onChange={(e) => setCourseSearch(e.target.value)} placeholder="e.g. B.Com, MCA, Diploma" className="mt-1 block w-full rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
                </label>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">Select courses to explore (optional)
                  <select multiple value={selectedCourses} onChange={(e) => setSelectedCourses(Array.from(e.target.selectedOptions, (option) => option.value))} className="mt-1 block w-full min-h-24 rounded-lg border bg-white p-2 dark:border-slate-700 dark:bg-slate-800">
                    {admissionCourses.filter((course) => course.toLowerCase().includes(courseSearch.toLowerCase())).map((course) => <option key={course} value={course}>{course}</option>)}
                  </select>
                </label>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">Annual budget (optional, in Rs)
                  <input type="number" min="0" value={admissionBudget} onChange={(e) => setAdmissionBudget(e.target.value)} placeholder="Enter your annual budget" className="mt-1 block w-full rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {["Explore courses", "Check admission eligibility", "Explain admission steps", "Understand fee structure", "Find scholarships", "Compare BCA vs B.Sc CS", "Explore placement options", "Suggest career paths"].map((suggestion) => <button key={suggestion} type="button" onClick={() => runAdmissionChat(suggestion)} className="rounded-lg border border-indigo-200 p-2 text-left text-xs text-indigo-700 hover:bg-indigo-50 dark:border-indigo-900 dark:text-indigo-200 dark:hover:bg-indigo-950/40">{suggestion}</button>)}
                </div>
              </> : <>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">Course interests (optional)
                  <select multiple value={selectedCourses} onChange={(e) => setSelectedCourses(Array.from(e.target.selectedOptions, (option) => option.value))} className="mt-1 block w-full min-h-20 rounded-lg border bg-white p-2 dark:border-slate-700 dark:bg-slate-800">
                    {admissionCourses.map((course) => <option key={course} value={course}>{course}</option>)}
                  </select>
                </label>
                <label className="block text-xs font-medium text-slate-600 dark:text-slate-300">Annual budget (optional, in Rs)
                  <input type="number" min="0" value={admissionBudget} onChange={(e) => setAdmissionBudget(e.target.value)} placeholder="Enter your annual budget" className="mt-1 block w-full rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
                </label>
                {admissionMessages.map((message, index) => <div key={`${index}-${message.role}`} className={`group flex ${message.role === "user" ? "justify-end" : "justify-start"}`}>
                  <div className={`max-w-[92%] rounded-2xl px-3 py-2 ${message.role === "user" ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-slate-800"}`}>
                    <div>{renderAdmissionAnswer(message.content)}</div>
                    {message.matches?.map((match, i) => <p key={i} className="mt-2 border-t border-slate-300 pt-2 text-xs dark:border-slate-600"><b>{match.program}</b> - {match.college}<br />Annual fee: Rs {match.fee} - Deadline: {match.deadline}</p>)}
                    {message.sources?.length > 0 && <div className="mt-2 border-t border-slate-300 pt-2 text-xs dark:border-slate-600"><p className="font-semibold">Reference documents</p>{message.sources.map((source, i) => <p key={i} className="mt-1">[{i + 1}] {source.url ? <a href={source.url} target="_blank" rel="noreferrer" className="text-indigo-600 underline dark:text-indigo-300">{source.title}</a> : <span>{source.title} ({source.filename})</span>} {source.academic_year && <span>- {source.academic_year}</span>}<span className="text-slate-500"> - retrieval confidence {Math.round(source.confidence * 100)}%</span></p>)}</div>}
                    {message.role === "assistant" && <button type="button" onClick={() => navigator.clipboard?.writeText(message.content)} className="mt-1 flex items-center gap-1 text-xs text-slate-500 hover:text-indigo-600" aria-label="Copy answer"><Copy className="h-3 w-3" />Copy</button>}
                  </div>
                </div>)}
                {admissionBusy && <div className="w-fit rounded-2xl bg-slate-100 px-4 py-3 text-slate-500 dark:bg-slate-800" role="status" aria-label="Assistant is typing"><span className="animate-pulse">EduAdda is thinking...</span></div>}
              </>}
            </div>
            <form onSubmit={runAdmissionChat} className="flex gap-2 border-t border-slate-200 p-3 dark:border-slate-700">
              <input aria-label="Ask an admission question" className="min-w-0 flex-1 rounded-lg border p-2 text-sm dark:border-slate-700 dark:bg-slate-800" value={admissionQuery} onChange={(e) => setAdmissionQuery(e.target.value)} placeholder="Ask about courses or admissions..." />
              <button disabled={admissionBusy || !admissionQuery.trim()} aria-label="Send question" className="rounded-lg bg-indigo-600 p-2 text-white hover:bg-indigo-700 disabled:opacity-50"><Send className="h-4 w-4" /></button>
            </form>
          </section>
        )}
        <button type="button" onClick={() => setAdmissionChatOpen((open) => !open)} className="ml-auto flex h-14 w-14 items-center justify-center rounded-full bg-indigo-600 text-white shadow-lg transition hover:bg-indigo-700" aria-label={admissionChatOpen ? "Close admission assistant" : "Open admission assistant"}>
          {admissionChatOpen ? <X className="h-6 w-6" /> : <MessageCircle className="h-6 w-6" />}
        </button>
      </div>
    </div>
  );
}
