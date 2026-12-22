import { useState, useRef, useEffect } from 'react'
import {
  Sparkles,
  Plus,
  MessageSquare,
  Compass,
  Code2,
  ShieldCheck,
  Network,
  User,
  ArrowUp,
  PanelLeftClose,
  Search,
  FileText,
  Bug,
  Activity,
  Workflow,
  BarChart3,
  BriefcaseBusiness,
  ChartNoAxesCombined,
} from 'lucide-react'
import { sendChatMessage } from '../lib/api'

const agentGroups = [
  {
    label: 'YOUR WORKSPACE',
    agents: [
      {
        id: 'auto',
        name: 'AI Assistant',
        description: 'Automatically selects the best specialist.',
        icon: MessageSquare,
        greeting: 'What can I help you accomplish today?',
        suggestions: [
          ['Analyze security risks', 'Identify threats and strengthen systems.', 'Analyze my cybersecurity risks and recommend defensive improvements.'],
          ['Build a startup strategy', 'Turn an idea into an actionable plan.', 'Help me develop a complete startup strategy for an AI business.'],
          ['Improve my business', 'Discover opportunities for growth.', 'Create a practical plan to improve business sales and revenue.'],
          ['Analyze business data', 'Find useful insights from your data.', 'Help me analyze business data and identify important performance metrics.'],
        ],
      },
      {
        id: 'cybersecurity',
        name: 'Cybersecurity',
        description: 'Security analysis and defensive protection.',
        icon: ShieldCheck,
        greeting: 'How can I help protect your systems?',
        suggestions: [
          ['Security assessment', 'Evaluate organizational security risks.', 'Create a cybersecurity risk assessment checklist.'],
          ['Threat analysis', 'Understand potential cyber threats.', 'Explain how to identify and respond to phishing and malware threats.'],
          ['Network protection', 'Strengthen your network defenses.', 'Recommend defensive network security improvements.'],
          ['Incident response', 'Prepare for security incidents.', 'Create a cybersecurity incident response plan.'],
        ],
      },
      {
        id: 'startup',
        name: 'Startup Intelligence',
        description: 'Research, planning and startup growth.',
        icon: Compass,
        greeting: "Let's turn your startup idea into reality.",
        suggestions: [
          ['Validate my idea', 'Test demand before building.', 'Help me validate my startup idea and identify target customers.'],
          ['Market research', 'Understand your market and competitors.', 'Conduct market research for my startup.'],
          ['Plan my MVP', 'Define your first product version.', 'Create an MVP roadmap with features and milestones.'],
          ['Launch strategy', 'Prepare your product launch.', 'Create a 30-day startup launch strategy.'],
        ],
      },
      {
        id: 'business',
        name: 'Business Operations',
        description: 'Workflows, productivity and business growth.',
        icon: Network,
        greeting: 'What business challenge can we solve?',
        suggestions: [
          ['Improve operations', 'Make daily workflows efficient.', 'Help me optimize my business operations.'],
          ['Grow revenue', 'Find practical sales opportunities.', 'Create a practical strategy to increase business revenue.'],
          ['Marketing strategy', 'Reach and convert customers.', 'Create a marketing strategy for my business.'],
          ['Customer growth', 'Improve customer acquisition.', 'Develop a customer acquisition and retention plan.'],
        ],
      },
    ],
  },
  {
    label: 'CYBERSECURITY SPECIALISTS',
    agents: [
      {
        id: 'threat_detection',
        name: 'Threat Detection',
        description: 'Identifies suspicious activity, phishing and security threats.',
        icon: ShieldCheck,
        greeting: `Let's identify and understand potential security threats.` ,
        suggestions: [
          ['Detect phishing', 'Identify suspicious email indicators.', 'Analyze this phishing email and identify its warning signs.'],
          ['Threat assessment', 'Evaluate potential security threats.', 'Help me assess potential cybersecurity threats to my organization.'],
          ['Suspicious activity', 'Investigate unusual behavior.', 'What indicators should I investigate when detecting suspicious system activity?'],
          ['Protect systems', 'Recommend defensive security measures.', 'Recommend practical defensive measures to reduce security threats.'],
        ],
      },
      {
        id: 'log_analyzer',
        name: 'Log Analyzer',
        description: 'Examines application, server and security logs.',
        icon: Search,
        greeting: 'Share your logs and I will help investigate them.',
        suggestions: [
          ['Analyze server logs', 'Find errors and unusual activity.', 'Analyze these server logs and identify errors and anomalies.'],
          ['Application errors', 'Investigate application failures.', 'Help me investigate application errors and their possible causes.'],
          ['Security logs', 'Identify suspicious log patterns.', 'Explain how to identify suspicious patterns in security logs.'],
          ['Log monitoring', 'Improve monitoring and visibility.', 'Design a practical log monitoring strategy.'],
        ],
      },
      {
        id: 'vulnerability_assessment',
        name: 'Vulnerability Assessment',
        description: 'Prioritizes authorized security findings and remediation.',
        icon: Bug,
        greeting: `Let's assess vulnerabilities and prioritize remediation.`,
        suggestions: [
          ['Assess vulnerabilities', 'Review reported security weaknesses.', 'Help me assess these reported vulnerabilities and their severity.'],
          ['Risk prioritization', 'Prioritize remediation work.', 'Create a vulnerability remediation priority framework.'],
          ['Security checklist', 'Review security configurations.', 'Create an authorized application security assessment checklist.'],
          ['Remediation plan', 'Plan practical fixes.', 'Create a remediation plan for identified security vulnerabilities.'],
        ],
      },
      {
        id: 'security_reporter',
        name: 'Security Reporter',
        description: 'Creates professional security and incident reports.',
        icon: FileText,
        greeting: `Let's turn security findings into clear professional reports.`,
        suggestions: [
          ['Incident report', 'Document a security incident.', 'Create a professional cybersecurity incident report template.'],
          ['Executive summary', 'Communicate security risks.', 'Create an executive summary for a cybersecurity assessment.'],
          ['Risk report', 'Present findings and impact.', 'Create a structured security risk report template.'],
          ['Remediation report', 'Document corrective actions.', 'Prepare a security remediation report template.'],
        ],
      },
    ],
  },
  {
    label: 'STARTUP SPECIALISTS',
    agents: [
      {
        id: 'market_research',
        name: 'Market Research',
        description: 'Researches markets, audiences and competitors.',
        icon: ChartNoAxesCombined,
        greeting: `Let's understand your market and discover opportunities.`,
        suggestions: [
          ['Market analysis', 'Understand your target market.', 'Create a market research plan for my startup.'],
          ['Competitor research', 'Compare competitors and positioning.', 'Help me analyze competitors in my target market.'],
          ['Customer segments', 'Identify potential customers.', 'Identify customer segments for my startup idea.'],
          ['Market opportunities', 'Explore unmet customer needs.', 'Help me identify market opportunities for an AI startup.'],
        ],
      },
      {
        id: 'business_planner',
        name: 'Business Planner',
        description: 'Develops business models, plans and MVP roadmaps.',
        icon: BriefcaseBusiness,
        greeting: `Let's build a structured plan for your business.`,
        suggestions: [
          ['Create business plan', 'Build a complete business plan.', 'Create a business plan for my startup idea.'],
          ['Business model', 'Design how your business creates value.', 'Help me design a sustainable business model.'],
          ['Pricing strategy', 'Plan your product pricing.', 'Develop a pricing strategy for my SaaS product.'],
          ['MVP roadmap', 'Plan product milestones.', 'Create a practical MVP development roadmap.'],
        ],
      },
    ],
  },
  {
    label: 'BUSINESS OPERATIONS SPECIALISTS',
    agents: [
      {
        id: 'workflow_assistant',
        name: 'Workflow Assistant',
        description: 'Improves business processes and task automation.',
        icon: Workflow,
        greeting: `Let's make your business workflows more efficient.`,
        suggestions: [
          ['Design a workflow', 'Organize tasks and responsibilities.', 'Design a workflow for managing customer enquiries.'],
          ['Process improvement', 'Reduce operational inefficiencies.', 'Help me improve my business processes.'],
          ['Task automation', 'Identify automation opportunities.', 'Suggest practical business tasks that can be automated.'],
          ['Team productivity', 'Improve team coordination.', 'Create a team productivity and task management workflow.'],
        ],
      },
      {
        id: 'data_analyst',
        name: 'Data Analyst',
        description: 'Interprets business data and identifies trends.',
        icon: BarChart3,
        greeting: `Let's turn your business data into useful insights.`,
        suggestions: [
          ['Analyze dataset', 'Discover trends and patterns.', 'Analyze my business dataset and identify important trends.'],
          ['Performance metrics', 'Understand business performance.', 'Help me define and analyze important business KPIs.'],
          ['Sales analysis', 'Understand sales performance.', 'Create a sales performance analysis framework.'],
          ['Data insights', 'Make data-driven decisions.', 'Explain how to turn business data into actionable insights.'],
        ],
      },
    ],
  },
]

const agents = agentGroups.flatMap(group => group.agents)

export default function AIChat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [activeAgent, setActiveAgent] = useState('auto')

  const textareaRef = useRef(null)
  const bottomRef = useRef(null)

  const selectedAgent =
    agents.find(agent => agent.id === activeAgent) || agents[0]

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  function newChat() {
    setMessages([])
    setInput('')
    setError('')
  }

  function selectAgent(agentId) {
    if (agentId === activeAgent) return

    setActiveAgent(agentId)
    setMessages([])
    setInput('')
    setError('')
  }

  async function handleSend(event) {
    event?.preventDefault()

    const message = input.trim()
    if (!message || loading) return

    setMessages(previous => [
      ...previous,
      {
        role: 'user',
        content: message,
        agent: activeAgent,
      },
    ])

    setInput('')
    setError('')
    setLoading(true)

    try {
      const result = await sendChatMessage(message, activeAgent)

      setMessages(previous => [
        ...previous,
{
  role: 'assistant',
  content: result.response,
  agent: result.specialist || activeAgent,
  specialist: result.specialist,
  specialistName: result.specialist_name,
  category: result.agent,
},
      ])
    } catch (err) {
      setError(err.message || 'Unable to reach NEXORA AI. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSend()
    }
  }

  return (
    <div className={`gemini-workspace ${sidebarOpen ? '' : 'sidebar-collapsed'}`}>
      <aside className="gemini-sidebar">
        <div className="gemini-sidebar-top">
          <button
            className="gemini-icon-button"
            onClick={() => setSidebarOpen(false)}
            title="Close sidebar"
          >
            <PanelLeftClose size={20} />
          </button>
          <span className="gemini-sidebar-brand">NEXORA</span>
        </div>

        <button className="gemini-new-chat" onClick={newChat}>
          <Plus size={18} />
          <span>New chat</span>
        </button>

        {agentGroups.map(group => (
          <div className="gemini-sidebar-section" key={group.label}>
            <span className="gemini-section-label">{group.label}</span>

            {group.agents.map(agent => {
              const Icon = agent.icon

              return (
                <button
                  key={agent.id}
                  type="button"
                  className={`gemini-nav-item ${activeAgent === agent.id ? 'active' : ''}`}
                  onClick={() => selectAgent(agent.id)}
                  aria-pressed={activeAgent === agent.id}
                  title={agent.description}
                >
                  <Icon size={17} />
                  <span>{agent.name}</span>
                </button>
              )
            })}
          </div>
        ))}

        <div className="gemini-sidebar-bottom">
          <div className="gemini-status-dot" />
          <span>AI systems operational</span>
        </div>
      </aside>

      <main className="gemini-main">
        <header className="gemini-topbar">
          <div className="gemini-topbar-left">
            {!sidebarOpen && (
              <button
                className="gemini-icon-button"
                onClick={() => setSidebarOpen(true)}
                title="Open sidebar"
              >
                <PanelLeftClose size={20} />
              </button>
            )}
            <span className="gemini-page-name">
              NEXORA <span>AI</span>
            </span>
          </div>

          <div className="gemini-model-label">
            <span className="gemini-status-dot" />
            {selectedAgent.name}
          </div>
        </header>

        <section className={`gemini-conversation ${messages.length ? 'has-messages' : ''}`}>
          {messages.length === 0 ? (
            <div className="gemini-welcome">
              <div className="gemini-welcome-icon">
                <Sparkles size={30} />
              </div>

              <div className="gemini-greeting">
                <span>Hello, welcome to</span>
                <h1><span>NEXORA</span> Intelligence.</h1>
                <p>{selectedAgent.greeting}</p>
                <small>{selectedAgent.description}</small>
              </div>

              <div className="gemini-suggestions">
                {selectedAgent.suggestions.map(([title, description, prompt], index) => {
                  const Icon = [ShieldCheck, Network, Compass, Code2][index]

                  return (
                    <button
                      className="gemini-suggestion"
                      key={title}
                      onClick={() => {
                        setInput(prompt)
                        textareaRef.current?.focus()
                      }}
                    >
                      <span className="gemini-suggestion-icon">
                        <Icon size={19} />
                      </span>
                      <span className="gemini-suggestion-text">
                        <strong>{title}</strong>
                        <small>{description}</small>
                      </span>
                    </button>
                  )
                })}
              </div>
            </div>
          ) : (
            <div className="gemini-messages">
              {messages.map((message, index) => {
                const messageAgent =
                  agents.find(agent => agent.id === message.agent)

                return (
                  <article
                    className={`gemini-message ${message.role}`}
                    key={index}
                  >
                    {message.role === 'user' ? (
                      <div className="gemini-user-avatar">
                        <User size={17} />
                      </div>
                    ) : (
                      <div className="gemini-ai-avatar">
                        <Sparkles size={18} />
                      </div>
                    )}

                    <div className="gemini-message-content">
                      {message.role === 'assistant' && (
                        <div className="gemini-agent-name">
NEXORA <span>· {message.specialistName || messageAgent?.name || 'AI Specialist'}</span>
                        </div>
                      )}
                      <div className="gemini-message-text">
                        {message.content}
                      </div>
                    </div>
                  </article>
                )
              })}

              {loading && (
                <div className="gemini-thinking">
                  <div className="gemini-ai-avatar">
                    <Sparkles size={18} />
                  </div>
                  <div>
                    <strong>{selectedAgent.name} is thinking</strong>
                    <div className="gemini-thinking-dots">
                      <i /><i /><i />
                    </div>
                  </div>
                </div>
              )}

              <div ref={bottomRef} />
            </div>
          )}
        </section>

        <div className="gemini-composer-area">
          {error && <div className="gemini-error">{error}</div>}

          <form className="gemini-composer" onSubmit={handleSend}>
            <textarea
              ref={textareaRef}
              value={input}
              onChange={event => setInput(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={`Message ${selectedAgent.name}...`}
              rows={2}
              maxLength={10000}
              disabled={loading}
            />

            <div className="gemini-composer-footer">
              <span className="gemini-composer-hint">
                <Sparkles size={14} /> Powered by NEXORA Intelligence
              </span>

              <button
                className="gemini-send-button"
                type="submit"
                disabled={loading || !input.trim()}
                title="Send message"
              >
                {loading ? <Sparkles size={18} /> : <ArrowUp size={20} />}
              </button>
            </div>
          </form>

          <p className="gemini-disclaimer">
            NEXORA can make mistakes. Verify important information.
          </p>
        </div>
      </main>
    </div>
  )
}
