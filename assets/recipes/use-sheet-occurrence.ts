"use client";

import {useCallback,useRef,useState} from "react";

export type SheetOccurrence = Readonly<{id:number;open:boolean;committed:boolean}>;

/** One externally-opened maintained Sheet root. Keep the external opener stable
 * outside the keyed root. A new open creates a new owner identity, even if the
 * earlier normal exit is still mounted. Close only the exact current owner.
 * The caller must still bind both actual Content/Overlay classes, release
 * changed-route focus, and condition ordinary autofocus on the current id.
 */
export function useSheetOccurrence(){
  const serial=useRef(0);
  const current=useRef<SheetOccurrence>({id:0,open:false,committed:false});
  const [occurrence,render]=useState(current.current);
  const open=useCallback(()=>{
    if(current.current.open)return current.current.id;
    const next={id:++serial.current,open:true,committed:false};
    current.current=next;render(next);return next.id;
  },[]);
  const close=useCallback((id:number,committed=false)=>{
    if(current.current.id!==id||!current.current.open)return false;
    const next={id,open:false,committed};
    current.current=next;render(next);return true;
  },[]);
  const isCurrent=useCallback((id:number)=>current.current.id===id,[]);
  return {occurrence,open,close,isCurrent};
}
