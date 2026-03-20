import React, { useState } from 'react';
import {
  AlertTriangle,
  BrainCircuit,
  FileText,
  Route,
  Sparkles,
  Target,
  Upload,
} from 'lucide-react';

const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';
const ACCEPTED_FILE_TYPES = '.txt,.md,.docx,.pdf';
const SUPPORTED_EXTENSIONS = ['txt', 'md', 'docx', 'pdf'];

function getExtension(filename) {
  return filename.split('.').pop()?.toLowerCase() ?? '';
}

function isSupportedFile(file) {
  return SUPPORTED_EXTENSIONS.includes(getExtension(file.name));
}

async function fileToBase64(file) {
  const buffer = await file.arrayBuffer();
  let binary = '';
  const bytes = new Uint8Array(buffer);
  const chunkSize = 0x8000;

  for (let offset = 0; offset < bytes.length; offset += chunkSize) {
    const chunk = bytes.subarray(offset, offset + chunkSize);
    binary += String.fromCharCode(...chunk);
  }

  return btoa(binary);
}

function SkillCard({ item }) {
  return (
    <div className="signal-card">
      <div className="signal-topline">
        <span className="signal-skill">{item.skill}</span>
        <span className={`level-badge level-${item.level.toLowerCase()}`}>{item.level}</span>
      </div>
      {typeof item.years === 'number' && <div className="signal-meta">{item.years}+ years detected</div>}
      {item.importance && <div className="signal-meta">{item.importance} in JD</div>}
      <p>{item.evidence}</p>
    </div>
  );
}

function App() {
  const [resumeText, setResumeText] = useState('');
  const [jdText, setJdText] = useState('');
  const [resumeFile, setResumeFile] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const canAnalyze = (resumeText.trim() || resumeFile) && (jdText.trim() || jdFile);

  const handleFileChange = (event, kind) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!isSupportedFile(file)) {
      setError('Upload .txt, .md, .docx, or .pdf files.');
      return;
    }

    setError('');
    if (kind === 'resume') {
      setResumeFile(file);
    } else {
      setJdFile(file);
    }
  };

  const resetAnalysis = () => {
    setResult(null);
    setError('');
  };

  const handleAnalyze = async () => {
    if (!canAnalyze) return;

    setLoading(true);
    setResult(null);
    setError('');

    try {
      const payload = {
        resume_text: resumeText,
        jd_text: jdText,
        resume_file: resumeFile
          ? {
              name: resumeFile.name,
              content_base64: await fileToBase64(resumeFile),
            }
          : null,
        jd_file: jdFile
          ? {
              name: jdFile.name,
              content_base64: await fileToBase64(jdFile),
            }
          : null,
      };

      const response = await fetch(`${API_BASE_URL}/api/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Analysis failed.');
      }

      setResult(data);
    } catch (error) {
      console.error('Error analyzing skills:', error);
      setError(error.message || 'Failed to connect to backend. Make sure it is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="hero">
        <span className="eyebrow">Adaptive onboarding engine</span>
        <h1>AI-Adaptive Onboarding</h1>
        <p>
          Paste content or upload <code>.txt</code>, <code>.md</code>, <code>.docx</code>, or <code>.pdf</code> files,
          then generate a grounded learning pathway from the internal catalog.
        </p>
      </header>

      {error && (
        <div className="error-banner">
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      {!result && (
        <div className="upload-section">
          <div className="input-group">
            <div className="input-field">
              <div className="input-header">
                <label>Applicant Resume</label>
                <label className="upload-button">
                  <Upload size={16} />
                  Upload file
                  <input
                    type="file"
                    accept={ACCEPTED_FILE_TYPES}
                    onChange={(event) => handleFileChange(event, 'resume')}
                  />
                </label>
              </div>
              <p className="field-note">Supports text files, exported DOCX resumes, and PDF uploads.</p>
              {resumeFile && (
                <div className="file-pill">
                  <FileText size={16} />
                  {resumeFile.name}
                </div>
              )}
              <textarea
                placeholder="Paste the resume content here, or combine pasted notes with an uploaded file."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
              />
            </div>
            <div className="input-field">
              <div className="input-header">
                <label>Target Job Description</label>
                <label className="upload-button">
                  <Upload size={16} />
                  Upload file
                  <input
                    type="file"
                    accept={ACCEPTED_FILE_TYPES}
                    onChange={(event) => handleFileChange(event, 'jd')}
                  />
                </label>
              </div>
              <p className="field-note">Upload the JD or paste the role requirements directly.</p>
              {jdFile && (
                <div className="file-pill">
                  <FileText size={16} />
                  {jdFile.name}
                </div>
              )}
              <textarea
                placeholder="Paste the job requirements here, or use an uploaded document."
                value={jdText}
                onChange={(e) => setJdText(e.target.value)}
              />
            </div>
          </div>

          <button
            className="btn-primary"
            onClick={handleAnalyze}
            disabled={!canAnalyze || loading}
          >
            <Sparkles size={20} style={{ display: 'inline', marginRight: '8px', verticalAlign: 'text-bottom' }} />
            Generate Personalized Pathway
          </button>
        </div>
      )}

      {loading && (
        <div className="loading-state">
          Analyzing skill signals, estimating experience levels, and mapping the gaps to grounded courses.
        </div>
      )}

      {result && (
        <div className="results-container">
          <div className="summary-grid">
            <div className="summary-card">
              <span className="summary-label">Resume skills</span>
              <strong>{result.extracted_user_skills.length}</strong>
            </div>
            <div className="summary-card">
              <span className="summary-label">JD skills</span>
              <strong>{result.extracted_jd_skills.length}</strong>
            </div>
            <div className="summary-card">
              <span className="summary-label">Detected gaps</span>
              <strong>{result.skill_gaps.length}</strong>
            </div>
            <div className="summary-card">
              <span className="summary-label">Catalog courses</span>
              <strong>{result.recommendations.length}</strong>
            </div>
          </div>

          <div className="results-grid">
            <section className="panel-card">
              <div className="section-heading">
                <FileText size={18} />
                <h2>Resume Skill Signals</h2>
              </div>
              <div className="signal-grid">
                {result.extracted_user_skills.length > 0 ? (
                  result.extracted_user_skills.map((item) => <SkillCard key={item.skill} item={item} />)
                ) : (
                  <p className="empty-copy">No known catalog skills were detected in the resume input.</p>
                )}
              </div>
            </section>

            <section className="panel-card">
              <div className="section-heading">
                <Target size={18} />
                <h2>Target Role Signals</h2>
              </div>
              <div className="signal-grid">
                {result.extracted_jd_skills.length > 0 ? (
                  result.extracted_jd_skills.map((item) => <SkillCard key={item.skill} item={item} />)
                ) : (
                  <p className="empty-copy">No known catalog skills were detected in the job description input.</p>
                )}
              </div>
            </section>
          </div>

          <section className="panel-card">
            <div className="section-heading">
              <AlertTriangle size={18} />
              <h2>Gap Analysis</h2>
            </div>
            <div className="gap-list">
              {result.skill_gaps.length > 0 ? (
                result.skill_gaps.map((gap) => (
                  <article key={gap.skill} className="gap-card">
                    <div className="gap-header">
                      <h3>{gap.skill}</h3>
                      <span className={`priority-badge priority-${gap.priority.toLowerCase()}`}>{gap.priority}</span>
                    </div>
                    <div className="gap-levels">
                      <span>Current: {gap.current_level}</span>
                      <span>Target: {gap.target_level}</span>
                    </div>
                    <p>{gap.explanation}</p>
                  </article>
                ))
              ) : (
                <p className="empty-copy">No critical gaps detected. The resume already matches the known role requirements.</p>
              )}
            </div>
          </section>

          <section className="panel-card">
            <div className="section-heading">
              <Route size={18} />
              <h2>Recommended Learning Pathway</h2>
            </div>
            <div className="timeline">
              {result.recommendations.length > 0 ? (
                result.recommendations.map((rec) => (
                  <article key={rec.course_id} className="timeline-item">
                    <div className="timeline-marker"></div>
                    <div className="course-meta">
                      <span className="course-id">{rec.course_id}</span>
                      <span>{rec.difficulty}</span>
                      <span>{rec.duration_hours}h</span>
                    </div>
                    <h3 className="course-title">{rec.course_name}</h3>
                    <div className="tags">
                      {rec.targeted_skills.map((skill) => (
                        <span key={skill} className="tag">
                          {skill}
                        </span>
                      ))}
                    </div>
                    <div className="reasoning-box">
                      <span className="reasoning-label">Why this course</span>
                      {rec.reasoning}
                    </div>
                  </article>
                ))
              ) : (
                <div className="timeline-item">
                  <div className="timeline-marker"></div>
                  <h3 className="course-title">No extra training required</h3>
                  <p className="empty-copy">The current resume already covers the detected role requirements.</p>
                </div>
              )}
            </div>
          </section>

          <section className="panel-card">
            <div className="section-heading">
              <BrainCircuit size={18} />
              <h2>Reasoning Trace</h2>
            </div>
            <ol className="trace-list">
              {result.reasoning_trace.map((step, index) => (
                <li key={`${index}-${step}`}>{step}</li>
              ))}
            </ol>
          </section>

          <div className="actions-row">
            <button className="btn-secondary" onClick={resetAnalysis}>
              Review Inputs
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
