import { profile } from './profile';

export const contactPurposes = {
  industry: { title: 'AI and ML leadership', action: 'Discuss leadership', subject: 'Industry: Applied ML or Data Science leadership', detail: 'Relevant leadership opportunities and applied ML work.' },
  research: { title: 'Research and PhD', action: 'Discuss research', subject: 'Research: PhD supervision or AI evaluation collaboration', detail: 'Research collaboration, supervision and AI evaluation.' },
  speaking: { title: 'Speaking', action: 'Discuss speaking', subject: 'Speaking invitation', detail: 'Technical talks, panels, podcasts and events.' },
  teaching: { title: 'Teaching', action: 'Discuss teaching', subject: 'Teaching or workshop invitation', detail: 'University sessions, workshops and AI education.' },
  mentoring: { title: 'Technical mentoring', action: 'Discuss mentoring', subject: 'Technical mentoring enquiry', detail: 'Mentoring conversations and technical development.' },
} as const;

export type ContactPurpose = keyof typeof contactPurposes;
export const contactHref = (purpose: ContactPurpose) =>
  `mailto:${profile.email}?subject=${encodeURIComponent(contactPurposes[purpose].subject)}`;
