import http from 'k6/http';
export const options = { vus: 50, iterations: 500 };
export default function () { http.get('http://web/api/jobs/00000000-0000-0000-0000-000000000000'); }
