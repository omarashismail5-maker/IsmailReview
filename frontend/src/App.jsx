
import { useState } from 'react'

function App() {
  const [mode, setMode] = useState('writing')
  const [draft, setDraft] = useState('')
  const [file, setFile] = useState(null)
  const [resumeResult, setResumeResult] = useState(null)
  const [resumeImprovedText, setResumeImprovedText] = useState('')
  const [resumeCopyMessage, setResumeCopyMessage] = useState('')
  const [resumeError, setResumeError] = useState('')
  const [resumeConsent, setResumeConsent] = useState(false)
  const [isResumeReviewing, setIsResumeReviewing] = useState(false)
  const [reviewResult, setReviewResult] = useState(null)
  const [improvedText, setImprovedText] = useState('')
  const [copyMessage, setCopyMessage] = useState('')
  const [reviewError, setReviewError] = useState('')
  const [isReviewing, setIsReviewing] = useState(false)
  const [isExporting, setIsExporting] = useState(false)
  const [exportError, setExportError] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [jobMatchResult, setJobMatchResult] = useState(null)
  const [jobMatchError, setJobMatchError] = useState('')
  const [isMatching, setIsMatching] = useState(false)
  const [tailoredBullet, setTailoredBullet] = useState('')
  const [jobCopyMessage, setJobCopyMessage] = useState('')

  async function handleWritingReview() {
    if (!draft.trim()) return

    setIsReviewing(true)
    setReviewError('')
    setReviewResult(null)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/review/writing',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ draft })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Review failed.')
      }

      setReviewResult(data)
      setImprovedText(data.review.improved_version)
      setCopyMessage('')

    } catch (error) {
      setReviewError(
        error instanceof TypeError
          ? 'Unable to connect to the server. Please try again later.'
          : error.message
      )
    } finally {
      setIsReviewing(false)
    }
  }

  async function handleResumeReview() {
    if (!file || !resumeConsent || isResumeReviewing) return

    setIsResumeReviewing(true)
    setResumeError('')
    setResumeResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('consent', 'true')

      const response = await fetch(
        'http://127.0.0.1:8000/review/resume',
        {
          method: 'POST',
          body: formData
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Resume review failed.')
      }

      setResumeResult(data)
      setResumeImprovedText(data.review.improved_version)
      setResumeCopyMessage('')

    } catch (error) {
      setResumeError(error.message)
    } finally {
      setIsResumeReviewing(false)
    }
  }

  async function handleJobMatch() {

    // Verify all required inputs are provided.
    if (!file || !jobDescription.trim() || !resumeConsent || isMatching) {
      return
    }

    setIsMatching(true)
    setJobMatchError('')
    setJobMatchResult(null)
    setExportError('')

    try {
      // Prepare the resume and job description.
      const formData = new FormData()

      formData.append('file', file)
      formData.append('job_description', jobDescription.trim())
      formData.append('consent', 'true')

      // Send the matching request to FastAPI.
      const response = await fetch(
        'http://127.0.0.1:8000/review/job-match',
        {
          method: 'POST',
          body: formData
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Job matching failed.'
        )
      }

      // Store the matching results.
      setJobMatchResult(data)
      setTailoredBullet(data.review.tailored_bullet)
      setJobCopyMessage('')

    } catch (error) {
      setJobMatchError(
        error instanceof TypeError
          ? 'Unable to connect to the server. Please try again later.'
          : error.message
      )
    } finally {
      setIsMatching(false)
    }
  }

  async function handlePDFExport(review) {
    if (!review || isExporting) return

    setIsExporting(true)
    setExportError('')

    try {
      // Request a PDF from our backend.
      const response = await fetch(
        'http://127.0.0.1:8000/export/pdf',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ review })
        }
      )

      if (!response.ok) {
        throw new Error('Unable to generate PDF.')
      }

      // Convert the response into a downloadable file.
      const pdfBlob = await response.blob()

      // Create a temporary URL for the PDF.
      const url = URL.createObjectURL(pdfBlob)

      // Trigger the browser download.
      const link = document.createElement('a')
      link.href = url
      link.download = 'match_score' in review
        ? 'IsmailReview_Job_Match.pdf'
        : 'IsmailReview_Feedback.pdf'

      document.body.appendChild(link)
      link.click()
      link.remove()

      // Release the temporary URL after download initiation.
      setTimeout(() => URL.revokeObjectURL(url), 1000)

    } catch (error) {
      setExportError(error.message)
    } finally {
      setIsExporting(false)
    }
  }

  // Configure submission behavior for each review mode.
  const reviewModes = {
    writing: {
      handler: handleWritingReview,
      disabled: !draft.trim() || isReviewing,
      loading: isReviewing,
      label: 'Analyze Writing'
    },
    resume: {
      handler: handleResumeReview,
      disabled: !file || !resumeConsent || isResumeReviewing,
      loading: isResumeReviewing,
      label: 'Analyze Resume'
    },
    job_match: {
      handler: handleJobMatch,
      disabled:
        !file ||
        !jobDescription.trim() ||
        !resumeConsent ||
        isMatching,
      loading: isMatching,
      label: 'Match Resume'
    }
  }

  const activeReview = reviewModes[mode]

  // Define the job matching feedback sections.
  const jobMatchSections = [
    {
      key: 'matching_skills',
      title: 'Matching Skills',
      color: 'text-green-400'
    },
    {
      key: 'relevant_experience',
      title: 'Relevant Experience',
      color: 'text-blue-400'
    },
    {
      key: 'missing_qualifications',
      title: 'Missing Qualifications',
      color: 'text-yellow-400'
    },
    {
      key: 'suggested_improvements',
      title: 'Suggested Improvements',
      color: 'text-purple-400'
    }
  ]

  return (
    <div className="min-h-screen bg-[#14171B] text-[#F0F1F3]">

      {/* Navigation */}
      <header className="border-b border-[#30343B]">
        <div className="mx-auto flex max-w-5xl items-center px-6 py-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#303640] font-semibold">
            IR
          </div>
          <div className="ml-3">
            <h1 className="text-xl font-semibold">IsmailReview</h1>
            <p className="text-xs text-gray-400">AI Writing Assistant</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-3xl px-6 py-14">

        <div className="mb-10">
          <h2 className="text-4xl font-semibold tracking-tight">
            Make every word count.
          </h2>
          <p className="mt-3 text-gray-400">
            Get personalized AI feedback to strengthen your
            resumes, essays, and application writing.
          </p>
        </div>

        {/* Review Mode Selection */}
        <div className="mb-6 flex gap-2 rounded-xl bg-[#22262C] p-1">
          <button
            onClick={() => {
              setMode('writing')
              setResumeConsent(false)
              setExportError('')
            }}
            className={`flex-1 rounded-lg px-4 py-3 text-sm font-medium transition ${
              mode === 'writing'
                ? 'bg-[#3B424C] text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            Writing Review
          </button>

          <button
            onClick={() => {
              setMode('resume')
              setExportError('')
            }}
            className={`flex-1 rounded-lg px-4 py-3 text-sm font-medium transition ${
              mode === 'resume'
                ? 'bg-[#3B424C] text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            Full Resume Review
          </button>
          <button
            onClick={() => {
              setMode('job_match')
              setResumeConsent(false)
              setExportError('')
            }}
            className={`flex-1 rounded-lg px-4 py-3 text-sm font-medium transition ${
              mode === 'job_match'
                ? 'bg-[#3B424C] text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            Job Matching
          </button>
        </div>

        {/* Review Workspace */}
        <section className="rounded-2xl border border-[#343941] bg-[#22262C] p-6">

          {mode === 'writing' ? (
            <>
              <h3 className="mb-2 text-lg font-semibold">Your Writing</h3>
              <p className="mb-5 text-sm text-gray-400">
                Paste your draft below to get started.
              </p>

              <textarea
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                placeholder="Start writing or paste your draft here..."
                className="h-56 w-full resize-y rounded-xl border border-[#3B424C] bg-[#191C21] p-4 text-sm text-white outline-none focus:border-[#8996A8]"
              />

              <p className="mt-2 text-right text-xs text-gray-500">
                {draft.trim() ? draft.trim().split(/\s+/).length : 0} words
              </p>
            </>
          ) : (
            <>
              <h3 className="mb-2 text-lg font-semibold">Upload Your Resume</h3>
              <p className="mb-5 text-sm text-gray-400">
                Upload a PDF or Word document for a complete review.
              </p>

              <label className="flex min-h-44 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-[#49515D] bg-[#191C21] p-6 text-center hover:border-[#8996A8]">
                <span className="font-medium">
                  {file ? file.name : 'Choose a resume'}
                </span>
                <span className="mt-2 text-sm text-gray-400">
                  PDF or DOCX
                </span>
                <input
                  type="file"
                  accept=".pdf,.docx"
                  className="hidden"
                  onChange={(e) => {
                    setFile(e.target.files?.[0] ?? null)
                    setResumeConsent(false)
                    setResumeResult(null)
                    setResumeError('')
                    setJobMatchResult(null)
                    setJobMatchError('')
                    setExportError('')
                  }}
                />
              </label>
              {/* Job Description Input */}
              {mode === 'job_match' && (
                <div className="mt-6">

                  <label
                    htmlFor="job-description"
                    className="mb-2 block text-lg font-semibold"
                  >
                    Job Description
                  </label>

                  <p className="mb-4 text-sm text-gray-400">
                    Paste the job description to compare it with your resume.
                  </p>

                  <textarea
                    id="job-description"
                    value={jobDescription}
                    onChange={(e) => {
                      setJobDescription(e.target.value)
                      setJobMatchResult(null)
                      setJobMatchError('')
                    }}
                    placeholder="Paste the job description here..."
                    className="h-56 w-full resize-y rounded-xl border border-[#3B424C] bg-[#191C21] p-4 text-sm text-white outline-none focus:border-[#8996A8]"
                  />

                  <p className="mt-2 text-right text-xs text-gray-500">
                    {jobDescription.trim()
                      ? jobDescription.trim().split(/\s+/).length
                      : 0} words
                  </p>

                </div>
              )}
              <label className="mt-5 flex items-start gap-3 text-sm text-gray-300">
                <input
                  type="checkbox"
                  checked={resumeConsent}
                  onChange={(e) => setResumeConsent(e.target.checked)}
                  className="mt-1 accent-[#AAB4BF]"
                />

                <span>
                  {mode === 'job_match'
                    ? "I understand that my resume's text and job description will be sent to OpenAI for AI-powered analysis."
                    : "I understand that my resume's text will be sent to OpenAI for AI-powered analysis."}
                </span>
              </label>
            </>
          )}

          <div className="mt-6 flex items-center justify-between gap-4">
            <span className="text-xs text-gray-500">
              AI-generated feedback may contain inaccuracies.
            </span>
            <button
              type="button"
              onClick={activeReview.handler}
              disabled={activeReview.disabled}
              className="rounded-lg bg-[#AAB4BF] px-6 py-3 text-sm font-semibold text-[#14171B] hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
            >
              {activeReview.loading
                ? 'Analyzing...'
                : activeReview.label}
            </button>
          </div>
        </section>
        {mode === 'writing' && reviewError && (
          <p role="alert" className="mt-6 text-red-400">
            {reviewError}
          </p>
        )}

        {mode === 'writing' && reviewResult && (
          <section className="mt-6 rounded-2xl border border-[#343941] bg-[#22262C] p-6">
            <div className="mb-4 flex items-center justify-between gap-3">

              <h3 className="text-xl font-semibold">
                Your AI Review
              </h3>

              <button
                type="button"
                onClick={() => handlePDFExport({
                  ...reviewResult.review,
                  improved_version: improvedText
                })}
                disabled={isExporting}
                className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isExporting ? 'Exporting...' : 'Download PDF'}
              </button>

            </div>
            <div className="space-y-6">

              {/* Writing Type and Score */}
              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-xl bg-[#191C21] p-4">
                  <p className="text-sm text-gray-400">Writing Type</p>
                  <p className="mt-2 font-semibold">
                    {reviewResult.input_type}
                  </p>
                </div>

                <div className="rounded-xl bg-[#191C21] p-4">
                  <p className="text-sm text-gray-400">Overall Score</p>
                  <p className="mt-2 text-2xl font-semibold">
                    {reviewResult.review.score}/10
                  </p>
                </div>
              </div>

              {/* Overall Impression */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Overall Impression
                </h4>
                <p className="leading-7 text-gray-300">
                  {reviewResult.review.overall_impression}
                </p>
              </div>

              {/* Strengths */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Strengths
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Areas for Improvement
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.weaknesses.map((weakness, index) => (
                    <li key={index}>{weakness}</li>
                  ))}
                </ul>
              </div>

              {/* Why It Matters */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Why It Matters
                </h4>
                <p className="leading-7 text-gray-300">
                  {reviewResult.review.why_it_matters}
                </p>
              </div>

              {/* Suggested Improvements */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Suggested Improvements
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.suggested_improvements.map(
                    (improvement, index) => (
                      <li key={index}>{improvement}</li>
                    )
                  )}
                </ul>
              </div>
     
              {/* Improved Version */}
              <div className="rounded-xl border border-[#49515D] bg-[#191C21] p-5">

                <h4 className="mb-2 text-lg font-semibold">
                  Improved Version
                </h4>

                <p className="mb-4 text-sm text-gray-400">
                  Edit the AI-generated suggestion or copy it.
                </p>

                <textarea
                  value={improvedText}
                  onChange={(e) => {
                    setImprovedText(e.target.value)
                    setCopyMessage('')
                  }}
                  className="min-h-36 w-full resize-y rounded-xl border border-[#3B424C] bg-[#14171B] p-4 text-sm leading-7 text-gray-200 outline-none focus:border-[#8996A8]"
                />

                <div className="mt-4 flex items-center justify-between gap-3">

                  <span className="text-xs text-gray-400" role="status">
                    {copyMessage}
                  </span>

                  <button
                    type="button"
                    disabled={!improvedText}
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(improvedText)
                        setCopyMessage('Copied to clipboard!')
                      } catch {
                        setCopyMessage('Unable to copy. Please select the text manually.')
                      }
                    }}
                    className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Copy Text
                  </button>

                </div>

              </div>

            </div>

          </section>
        )}
        {/* Full Resume Review Results */}
        
        {/* Display the complete resume analysis */}
        {mode === 'resume' && resumeResult && (
          <section className="mt-6 rounded-2xl border border-[#343941] bg-[#22262C] p-6">
            <div className="flex items-center justify-between gap-3">

              <h3 className="text-xl font-semibold">
                Your Resume Review
              </h3>

              <button
                type="button"
                onClick={() => handlePDFExport({
                  ...resumeResult.review,
                  improved_version: resumeImprovedText
                })}
                disabled={isExporting}
                className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isExporting ? 'Exporting...' : 'Download PDF'}
              </button>

            </div>
            <p className="mt-2 text-sm text-gray-400">
              Analyzed: {resumeResult.filename}
            </p>

            <div className="mt-6 space-y-6">

              {/* Overall Score */}
              <div className="rounded-xl bg-[#191C21] p-4">
                <p className="text-sm text-gray-400">
                  Overall Resume Score
                </p>
                <p className="mt-2 text-3xl font-semibold">
                  {resumeResult.review.score}/10
                </p>
              </div>

              {/* Overall Impression */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Overall Impression
                </h4>
                <p className="leading-7 text-gray-300">
                  {resumeResult.review.overall_impression}
                </p>
              </div>

              {/* Strengths */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Strengths
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Areas for Improvement
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.weaknesses.map((weakness, index) => (
                    <li key={index}>{weakness}</li>
                  ))}
                </ul>
              </div>

              {/* Why It Matters */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Why It Matters
                </h4>
                <p className="leading-7 text-gray-300">
                  {resumeResult.review.why_it_matters}
                </p>
              </div>

              {/* Suggested Improvements */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Suggested Improvements
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.suggested_improvements.map(
                    (improvement, index) => (
                      <li key={index}>{improvement}</li>
                    )
                  )}
                </ul>
              </div>

              {/* Example Improved Bullet */}
              <div className="rounded-xl border border-[#49515D] bg-[#191C21] p-5">

                <h4 className="mb-2 text-lg font-semibold">
                  Example Improved Bullet
                </h4>

                <p className="mb-4 text-sm text-gray-400">
                  Edit the AI-generated suggestion or copy it.
                </p>

                <textarea
                  value={resumeImprovedText}
                  onChange={(e) => {
                    setResumeImprovedText(e.target.value)
                    setResumeCopyMessage('')
                  }}
                  className="min-h-36 w-full resize-y rounded-xl border border-[#3B424C] bg-[#14171B] p-4 text-sm leading-7 text-gray-200 outline-none focus:border-[#8996A8]"
                />

                <div className="mt-4 flex items-center justify-between">

                  <span className="text-xs text-gray-400">
                    {resumeCopyMessage}
                  </span>

                  <button
                    type="button"
                    disabled={!resumeImprovedText}
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(resumeImprovedText)
                        setResumeCopyMessage('Copied to clipboard!')
                      } catch {
                        setResumeCopyMessage('Unable to copy.')
                      }
                    }}
                    className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] hover:bg-white disabled:opacity-50"
                  >
                    Copy Text
                  </button>

                </div>

              </div>

            </div>
          </section>
        )}

        {/* Display resume review errors */}
        {mode === 'resume' && resumeError && (
          <div
            role="alert"
            className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
          >
            {resumeError}
          </div>
        )}

        {/* Job Matching Results */}
        {mode === 'job_match' && jobMatchResult && (
          <section className="mt-6 rounded-2xl border border-[#343941] bg-[#22262C] p-6">

            <div className="flex items-center justify-between gap-3">

              <h3 className="text-xl font-semibold">
                Job Matching Results
              </h3>

              <button
                type="button"
                onClick={() => handlePDFExport({
                  ...jobMatchResult.review,
                  tailored_bullet: tailoredBullet
                })}
                disabled={isExporting}
                className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isExporting ? 'Exporting...' : 'Download PDF'}
              </button>

            </div>

            <p className="mt-2 text-sm text-gray-400">
              Analyzed: {jobMatchResult.filename}
            </p>

            <div className="mt-6 space-y-6">

              {/* Match Score */}
              <div className="rounded-xl bg-[#191C21] p-5">

                <div className="flex items-center justify-between">
                  <h4 className="text-lg font-semibold">
                    Resume Match Score
                  </h4>

                  <span className="text-3xl font-semibold">
                    {jobMatchResult.review.match_score}/100
                  </span>
                </div>

                {/* Dynamic progress bar */}
                <div
                  role="progressbar"
                  aria-label="Resume match score"
                  aria-valuenow={jobMatchResult.review.match_score}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  className="mt-4 h-3 overflow-hidden rounded-full bg-[#343941]"
                >
                  <div
                    className={`h-full rounded-full transition-all duration-500 ${
                      jobMatchResult.review.match_score >= 80
                        ? 'bg-green-500'
                        : jobMatchResult.review.match_score >= 60
                          ? 'bg-yellow-500'
                          : 'bg-red-400'
                    }`}
                    style={{
                      width: `${jobMatchResult.review.match_score}%`
                    }}
                  />
                </div>

                <p className="mt-3 text-xs text-gray-400">
                  This score estimates resume alignment with the job
                  description and does not predict hiring outcomes.
                </p>

              </div>

              {/* Overall Alignment */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Overall Alignment
                </h4>

                <p className="leading-7 text-gray-300">
                  {jobMatchResult.review.overall_alignment}
                </p>
              </div>

              {/* Dynamic Job Matching Feedback Sections */}
              {jobMatchSections.map((section) => {

                const items = jobMatchResult.review[section.key]

                return (
                  <div
                    key={section.key}
                    className="rounded-xl bg-[#191C21] p-5"
                  >

                    <h4 className={`mb-3 text-lg font-semibold ${section.color}`}>
                      {section.title}
                    </h4>

                    {items.length > 0 ? (
                      <ul className="list-disc space-y-2 pl-5 text-gray-300">
                        {items.map((item, index) => (
                          <li key={index} className="leading-7">
                            {item}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-sm text-gray-400">
                        No items identified.
                      </p>
                    )}

                  </div>
                )
              })}

              {/* Tailored Resume Bullet */}
              <div className="rounded-xl border border-[#49515D] bg-[#191C21] p-5">

                <h4 className="mb-2 text-lg font-semibold">
                  Tailored Resume Bullet
                </h4>

                <p className="mb-4 text-sm text-gray-400">
                  Edit the AI-generated suggestion to better align
                  your experience with the job description.
                </p>

                <textarea
                  aria-label="Tailored resume bullet"
                  value={tailoredBullet}
                  onChange={(e) => {
                    setTailoredBullet(e.target.value)
                    setJobCopyMessage('')
                  }}
                  placeholder="No tailored bullet generated due to insufficient evidence."
                  className="min-h-36 w-full resize-y rounded-xl border border-[#3B424C] bg-[#14171B] p-4 text-sm leading-7 text-gray-200 outline-none focus:border-[#8996A8]"
                />

                <div className="mt-4 flex items-center justify-between gap-3">

                  <span className="text-xs text-gray-400" role="status">
                    {jobCopyMessage}
                  </span>

                  <button
                    type="button"
                    disabled={!tailoredBullet.trim()}
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(tailoredBullet)
                        setJobCopyMessage('Copied to clipboard!')
                      } catch {
                        setJobCopyMessage('Unable to copy. Please select the text manually.')
                      }
                    }}
                    className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Copy Text
                  </button>

                </div>

              </div>

            </div>

          </section>
        )}

        {/* Display job matching errors */}
        {mode === 'job_match' && jobMatchError && (
          <div
            role="alert"
            className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
          >
            {jobMatchError}
          </div>
        )}

        {/* Display PDF export errors */}
        {exportError && (
          <p role="alert" className="mt-6 text-red-400">
            {exportError}
          </p>
        )}
      </main>
    </div>
  )
}

export default App