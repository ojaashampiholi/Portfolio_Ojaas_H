export const profile = {
  name: 'Ojaas Hampiholi', role: 'Data Scientist, AI Engineer, and ML Engineer',
  headline: 'Builder.',
  intro: 'I’m a builder, learner, and teacher who likes exploring how technology works, turning ideas into useful systems, and making what I learn easier for others to understand and build on.',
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
  name:'From customer signals to production decisions',
  summary:'I lead data science work across audience segmentation, product recommendations, and production ML for Samsung’s TV customer engagement.',
  tags:['Customer intelligence','ML platforms'],
  context:'Samsung Electronics America · Data Scientist · Jan 2023–present',
  problem:'Help CRM and Digital Marketing teams prioritize audiences and replace heuristic segmentation with ML-driven decisions.',
  decisions:[
    {
      title:'Product recommendations',
      body:'I led the move from product affinity scores to a model that ranked recommendations. I decided how to handle products with little interaction history and set the criteria for rolling out and monitoring the system. That meant owning the decisions before and after model training: what the model should rank, where the available data fell short, and what we needed to see before expanding its use.',
    },
    {
      title:'Support automation',
      body:'I led the project from development through deployment. The team owned individual pieces; I was accountable for how they worked together, for getting the system into production, and for reporting progress to leadership.',
    },
    {
      title:'Retailer segmentation',
      body:'I proposed tailoring audience segments to each retailer. A simpler baseline beat my first approach. I went back to the audience behaviour, used it to define a different set of groups, and tested the new approach against both earlier versions. It performed better in historical and live tests, so I had a reason to change direction rather than defend the original design.',
    },
  ],
  boundary:'Internal implementation details and code are not published here.',
 },
 {slug:'payments-ml',hat:'ML engineer',workplace:'Amazon',roleTitle:'Software Development Engineer, Payments ML',tenure:'June 2021–January 2023',category:'AMAZON · ML SYSTEMS',name:'Payment decisions, built for production',summary:'Real-time payment ranking with end-to-end Spark pipelines and monitoring that grew into a shared ML framework.',signal:'8',signalLabel:'models using the observability template',tags:['Spark','AWS','Observability'],context:'Amazon · Software Development Engineer, Payments ML · Jun 2021–Jan 2023',problem:'Rank payment options for checkout and retry flows while keeping model performance, system health, and data handling observable.',approach:['Built Spark pipelines for feature engineering, training, and validation, with QuickSight monitoring.','Deployed personalized payment rankings optimized for payment success probability and chargeback reduction.','Evolved model monitoring into a reusable framework using AWS CDK, CloudWatch, and QuickSight.','Combined automated PII/schema validation and CI/CD gates with governance reviews for data handling and deletion workflows.'],outcome:'The payment model achieved AUC greater than 0.92. The observability template was adopted across eight production models.',boundary:'Model figures and adoption are reported in my résumé. Dataset details, evaluation methodology, and internal code are not public in this portfolio.'},
 {slug:'litlens',hat:'AI engineer',workplace:'Independent exploration',roleTitle:'AI engineer',tenure:'Personal project',category:'INDEPENDENT · RESEARCH INTELLIGENCE',name:'LitLens',summary:'A research intelligence system connecting document ingestion, LLM extraction, embedding-based clustering, and ranking.',signal:'RAG',signalLabel:'research intelligence pipeline',tags:['RAG','LLM extraction','Embeddings'],context:'Independent project · Locally deployed',problem:'Turn scientific papers, patents, and technical reports into structured, navigable research intelligence.',approach:['Built automated ingestion of open-source research documents.','Used LLM-based structured extraction, embedding-driven clustering, and multi-signal ranking.','Deployed the end-to-end system locally for active use.'],outcome:'A locally deployed research workflow. The next architecture explores versioned analyses, event-driven behavior tracking, and decoupled scoring.',boundary:'Personalization, knowledge-graph recommendations, Raspberry Pi hosting, and cloud productization are planned directions, not completed capabilities.'},
 {slug:'cvpilot-ai',hat:'AI engineer',workplace:'Independent exploration',roleTitle:'AI engineer',tenure:'Personal project',category:'INDEPENDENT · GENERATIVE AI',name:'CVPilot AI',summary:'A local LLaMA-powered résumé builder with two-stage verification and role-aware template selection.',signal:'2',signalLabel:'verification stages',tags:['LLaMA','Grounding','Evaluation'],context:'Independent project · Locally deployed',problem:'Convert project details into role-tailored résumé bullets while reducing unsupported claims.',approach:['Built a local LLM workflow to transform project details into ATS-oriented, role-tailored bullets.','Added LLM-as-judge review and keyword grounding as two verification stages.','Ranked best-fit formats across ten résumé templates based on role fit.'],outcome:'A locally deployed résumé-building workflow with a verification pipeline designed to reduce hallucinations.',boundary:'No quantitative hallucination-reduction or ATS performance benchmark is claimed. No public demo or source repository has been supplied.'}
];
