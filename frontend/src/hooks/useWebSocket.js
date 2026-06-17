import {useEffect,useState} from "react";import {API_BASE} from "../utils/constants";
export function useWebSocket(sessionId){const[event,setEvent]=useState(null);useEffect(()=>{if(!sessionId)return;const url=API_BASE.replace(/^http/,"ws")+`/ws/analysis/${sessionId}`;const ws=new WebSocket(url);ws.onmessage=e=>setEvent(JSON.parse(e.data));return()=>ws.close();},[sessionId]);return event;}
