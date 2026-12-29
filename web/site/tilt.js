// Project gravity onto the current screen so portrait and landscape feel the same.
// This avoids jumps in beta/gamma at the Euler angle boundaries. No compass needed.
const rad=Math.PI/180;
function pose(beta,gamma,angle){
  const b=beta*rad, g=gamma*rad, a=angle*rad;
  const right=Math.sin(g)*Math.cos(b), down=Math.sin(b), normal=Math.cos(g)*Math.cos(b);
  const x=right*Math.cos(a)+down*Math.sin(a);
  const y=down*Math.cos(a)-right*Math.sin(a);
  return {roll:Math.atan2(x,Math.hypot(y,normal)),pitch:Math.atan2(y,normal),angle};
}
function response(delta){
  const d=Math.atan2(Math.sin(delta),Math.cos(delta));
  // Ignore hand tremor, then roll off gently at the edge of the artwork.
  return Math.sign(d)*Math.tanh(Math.max(0,Math.abs(d)-.55*rad)/(11*rad));
}

export function createTilt(button,notice){
  const input={x:0,y:0,setRunning};
  const orientation=window.DeviceOrientationEvent;
  let enabled=false, running=false, asking=false, listening=false;
  let origin=null, timeout, announce=false, settlingUntil=0;
  const available=matchMedia('(pointer: coarse)').matches ||
    (navigator.maxTouchPoints>0 && matchMedia('(hover: none)').matches);
  button.hidden=!available;
  if(!available)return input;

  function read({beta,gamma}){
    if(!Number.isFinite(beta)||!Number.isFinite(gamma))return;
    // Some WebKit hosts report a screen angle relative to a landscape display
    // even in portrait. Prefer the device's window angle when available.
    const angle=window.orientation??screen.orientation?.angle??0;
    const current=pose(beta,gamma,angle);
    if(origin && origin.angle!==angle)settlingUntil=performance.now()+350;
    if(!origin||performance.now()<settlingUntil){
      origin=current;
      input.x=input.y=0;
      clearTimeout(timeout);
      if(announce)notice('倾斜已开启，轻轻转动手机试试');
      announce=false;
      return;
    }
    input.x=response(current.roll-origin.roll);
    input.y=response(current.pitch-origin.pitch);
  }
  function sync(){
    button.disabled=asking||!running;
    button.setAttribute('aria-pressed',String(enabled));
    button.title=!running?'先开启动效':enabled?'关闭倾斜视差':'开启倾斜视差';
    button.setAttribute('aria-label',button.title);
    const active=enabled&&running;
    if(listening===active)return;
    listening=active;
    origin=null;
    input.x=input.y=settlingUntil=0;
    clearTimeout(timeout);
    if(active){
      window.addEventListener('deviceorientation',read);
      timeout=setTimeout(()=>{
        enabled=false;
        sync();
        notice('未收到方向数据，请检查浏览器权限。自动动效仍可使用。');
      },4500);
    }else window.removeEventListener('deviceorientation',read);
  }
  function setRunning(value){
    running=value;
    if(available)sync();
  }
  button.onclick=async()=>{
    if(enabled){
      enabled=false;
      sync();
      notice('已关闭倾斜视差');
      return;
    }
    if(!window.isSecureContext||!orientation){
      notice('当前浏览器无法读取方向，请用手机浏览器打开 HTTPS 页面。');
      return;
    }
    // Safari requires this call inside the original button gesture.
    asking=true;
    sync();
    try{
      if(typeof orientation.requestPermission==='function' &&
         await orientation.requestPermission()!=='granted'){
        notice('未授权运动与方向访问，已保留自动动效。');
        return;
      }
      enabled=announce=true;
    }catch{
      notice('无法获取方向权限，已保留自动动效。');
    }finally{
      asking=false;
      sync();
    }
  };
  return input;
}
