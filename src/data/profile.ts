export const profile = {
  name: 'Ojaas Hampiholi', role: 'Data Scientist',
  headline: 'Building reliable AI, from research to production',
  intro: 'I lead applied ML work for TV customer engagement at Samsung. In my independent research, I study when AI evaluators disagree and when to ask for human review.',
  aim: 'Currently thinking about AI, intelligent systems, products, and what humans should do with all this new technology. I build systems, write about ideas, and occasionally try to figure out where technology is going next.',
  email: 'ojaas2013@gmail.com', linkedin: 'https://www.linkedin.com/in/ojaashampiholi/', github: 'https://github.com/ojaashampiholi'
};
export const identities = [
  {name:'LinkedIn', url:'https://www.linkedin.com/in/ojaashampiholi/', note:'Roles, dates, and the work history.'},
  {name:'GitHub', url:'https://github.com/ojaashampiholi', note:'Public code under the same name.'},
  {name:'Medium', url:'https://medium.com/@ojaashampiholi', note:'Essays on agents, incident reports, and production ML.'},
  {name:'Kaggle', url:'https://www.kaggle.com/ojaashampiholi', note:'Notebooks under the same name.'}
];
export const cosmicNotebookUrl = 'https://ojaashampiholi.github.io/the-cosmic-notebook/';

export const outside = [
  {name:'The Cosmic Notebook', url:cosmicNotebookUrl, note:'Astronomy notes, separate from the work.'},
  {name:'Substack', url:'https://ojaashampiholi.substack.com/', note:'Fiction, separate from the work.'}
];
export const projects = [
 {
  slug:'customer-intelligence',
  hat:'Data scientist',
  workplace:'Samsung Electronics America',
  roleTitle:'Data Scientist, Customer Intelligence',
  tenure:'January 2023–present',
  category:'SAMSUNG · PRODUCTION ML',
  name:'How I lead applied ML for Samsung TV customers',
  seoTitle:'Samsung TV personalization and applied ML leadership',
  seoDescription:'How Ojaas Hampiholi leads applied ML for Samsung TV customer engagement, from product ranking and retail audience tests to support automation.',
  summary:'I lead work that helps Samsung choose which customers to reach, which products to recommend, and how to route support requests.',
  tags:['Customer intelligence','ML platforms'],
  context:'Samsung Electronics America · Data Scientist · Jan 2023–present',
  problem:'Help CRM and Digital Marketing teams prioritize audiences and replace heuristic segmentation with ML-driven decisions.',
  decisions:[
    {
      title:'How I prioritized two off-roadmap requests',
      id:'roadmap-prioritization',
      body:'Two leaders from different organizations brought me requests that served different goals. Neither request was on our roadmap. Our team handles both applied ML and ad hoc analysis, so I kept both in scope but gave them different priorities: the modeling work came first, and the analysis request was secondary.',
    },
    {
      title:'Product recommendations',
      body:'I led the move from product affinity scores to a model that ranked recommendations. I decided how to handle products with little interaction history and set the criteria for rolling out and monitoring the system. That meant owning the decisions before and after model training: what the model should rank, where the available data fell short, and what we needed to see before expanding its use.',
    },
    {
      title:'Support automation',
      body:'I led the project from development through deployment. The team owned individual pieces; I was accountable for how they worked together, for getting the system into production, and for reporting progress to leadership.',
    },
    {
      title:'Why I changed the retailer segmentation plan',
      id:'retailer-segmentation',
      summary:'I own the applied ML roadmap for Samsung TV customer engagement. When a simpler baseline beat my first design for retailer audiences, I regrouped customers based on what they did. Those groups beat both earlier approaches on historical data and in live tests.',
      steps:[
        {title:'What I tried',body:'I proposed a different way to group customers for each retailer, so the marketing team could decide which audiences to reach.'},
        {title:'What changed my mind',body:'A simpler baseline performed better than my first design. I used what customers actually did to define a third set of groups, then tested it against both earlier approaches.'},
        {title:'What held up',body:'The new groups performed better than both alternatives on historical data and in live tests. That gave me a reason to change direction rather than defend my original design.'},
      ],
    },
  ],
  boundary:'Internal implementation details and code are not published here.',
 },
 {slug:'payments-ml',hat:'ML engineer',workplace:'Amazon',roleTitle:'Software Development Engineer, Payments ML',tenure:'June 2021–January 2023',category:'AMAZON · ML SYSTEMS',name:'Payment decisions, built for production',summary:'Real-time payment ranking with end-to-end Spark pipelines and monitoring that grew into a shared ML framework.',signal:'8',signalLabel:'models using the observability template',tags:['Spark','AWS','Observability'],context:'Amazon · Software Development Engineer, Payments ML · Jun 2021–Jan 2023',problem:'Rank payment options for checkout and retry flows while keeping model performance, system health, and data handling observable.',approach:['Built Spark pipelines for feature engineering, training, and validation, with QuickSight monitoring.','Deployed personalized payment rankings optimized for payment success probability and chargeback reduction.','Evolved model monitoring into a reusable framework using AWS CDK, CloudWatch, and QuickSight.','Combined automated PII/schema validation and CI/CD gates with governance reviews for data handling and deletion workflows.'],outcome:'The payment model achieved AUC greater than 0.92. The observability template was adopted across eight production models.',boundary:'Model figures and adoption are reported in my résumé. Dataset details, evaluation methodology, and internal code are not public in this portfolio.'},
 {slug:'litlens',hat:'AI engineer',workplace:'Independent exploration',roleTitle:'AI engineer',tenure:'Personal project',category:'INDEPENDENT · RESEARCH INTELLIGENCE',name:'LitLens',summary:'A research intelligence system connecting document ingestion, LLM extraction, embedding-based clustering, and ranking.',signal:'RAG',signalLabel:'research intelligence pipeline',tags:['RAG','LLM extraction','Embeddings'],context:'Independent project · Locally deployed',problem:'Turn scientific papers, patents, and technical reports into structured, navigable research intelligence.',approach:['Built automated ingestion of open-source research documents.','Used LLM-based structured extraction, embedding-driven clustering, and multi-signal ranking.','Deployed the end-to-end system locally for active use.'],outcome:'A locally deployed research workflow. The next architecture explores versioned analyses, event-driven behavior tracking, and decoupled scoring.',boundary:'Personalization, knowledge-graph recommendations, Raspberry Pi hosting, and cloud productization are planned directions, not completed capabilities.'},
 {slug:'cvpilot-ai',hat:'AI engineer',workplace:'Independent exploration',roleTitle:'AI engineer',tenure:'Personal project',category:'INDEPENDENT · GENERATIVE AI',name:'CVPilot AI',summary:'A local LLaMA-powered résumé builder with two-stage verification and role-aware template selection.',signal:'2',signalLabel:'verification stages',tags:['LLaMA','Grounding','Evaluation'],context:'Independent project · Locally deployed',problem:'Convert project details into role-tailored résumé bullets while reducing unsupported claims.',approach:['Built a local LLM workflow to transform project details into ATS-oriented, role-tailored bullets.','Added LLM-as-judge review and keyword grounding as two verification stages.','Ranked best-fit formats across ten résumé templates based on role fit.'],outcome:'A locally deployed résumé-building workflow with a verification pipeline designed to reduce hallucinations.',boundary:'No quantitative hallucination-reduction or ATS performance benchmark is claimed. No public demo or source repository has been supplied.'}
];
