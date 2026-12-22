export type Workflow = {topic:string;index:number;total:number;text:string;where:string;editor:string;kind:string;history:string[]};
export type Scene = {version:string;mode:string;object_type:string|null;tool:string;workspace?:string;object_name?:string;material_count:number;camera:boolean;properties:string;shading:string;editors:string[]};
export type State = {connected:boolean;packet:null|{session:string;state:Scene;workflow:Workflow;notice:string;ack:string;tamil:boolean};preview:boolean;frameTime:number|null;frameNote:string;voiceNote:string;voiceBusy:boolean;pending:boolean;engine:string};
export type Result = {ok:boolean;message?:string;offline?:boolean;topic?:string;steps?:{text:string;where:string}[]};
let token='';
export async function read<T>(path:string):Promise<T>{const r=await fetch(path,{cache:'no-store'});if(!r.ok)throw Error('Local service unavailable');return r.json() as Promise<T>}
export async function act(data:Record<string,unknown>):Promise<Result>{if(!token)token=(await read<{token:string}>('/api/session')).token;const r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Rook-Token':token},body:JSON.stringify(data)});if(r.status===403){token='';throw Error('Service restarted. Retry the action.')}const result=await r.json();if(!r.ok)throw Error(result.message||'Local action failed');return result as Result}
