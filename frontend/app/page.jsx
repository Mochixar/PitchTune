'use client'
import React, { useEffect, useState } from 'react'
import dynamic from 'next/dynamic'
import { Suspense } from 'react'
import '../app/globals.css'

const Canvas = dynamic(() => import('@react-three/fiber').then(mod => mod.Canvas), { ssr: false })
const VocalNebula = dynamic(() => import('../components/VocalNebula').then(mod => mod.VocalNebula), { ssr: false })

export default function Page(){
  const [analyzer, setAnalyzer] = useState({energy:0.1,pitch:220})
  const [profiles, setProfiles] = useState([])
  const [userId, setUserId] = useState('')
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(()=>{
    const refresh = async ()=>{
      try{
        const res = await fetch('http://localhost:8000/profiles')
        const data = await res.json()
        setProfiles(data.profiles || [])
      }catch(e){}
    }
    refresh()
    const id = setInterval(refresh, 5000)
    return ()=>clearInterval(id)
  },[])

  const handleCreateProfile = async (e)=>{
    e.preventDefault()
    if(!file || !userId) return
    setLoading(true)
    const form = new FormData()
    form.append('user_id', userId)
    form.append('audio', file)
    try{
      const res = await fetch('http://localhost:8000/profiles', {method:'POST', body:form})
      if(res.ok){
        setUserId('')
        setFile(null)
        setResult({type:'success', msg:'Profile created!'})
        setTimeout(()=>setResult(null),3000)
      }
    }catch(e){
      setResult({type:'error', msg:e.message})
    }finally{
      setLoading(false)
    }
  }

  const handleIdentify = async (e)=>{
    e.preventDefault()
    if(!file) return
    setLoading(true)
    const form = new FormData()
    form.append('audio', file)
    try{
      const res = await fetch('http://localhost:8000/identify', {method:'POST', body:form})
      if(res.ok){
        const data = await res.json()
        const metrics = data.metrics || {}
        const energy = (metrics.energy_map && metrics.energy_map.length>0) ? metrics.energy_map.reduce((a,b)=>a+b,0)/metrics.energy_map.length : 0.1
        const pitch = (metrics.pitch_trajectory && metrics.pitch_trajectory.length>0) ? metrics.pitch_trajectory[Math.floor(metrics.pitch_trajectory.length/2)] : 220
        setAnalyzer({energy, pitch})
        setResult({type:'identify', data})
        setFile(null)
      }else if(res.status===400){
        setResult({type:'error', msg:'No profiles in database'})
      }
    }catch(e){
      setResult({type:'error', msg:e.message})
    }finally{
      setLoading(false)
    }
  }

  return (
    <div className="page-root">
      <div className="hud">
        <h1>PitchTune — Neon Identification</h1>
      </div>
      <div className="control-panel">
        <div className="section">
          <h3>Create Profile</h3>
          <form onSubmit={handleCreateProfile} className="form">
            <input type="text" placeholder="User ID" value={userId} onChange={e=>setUserId(e.target.value)} />
            <input type="file" accept="audio/*" onChange={e=>setFile(e.target.files?.[0]||null)} />
            <button type="submit" disabled={loading}>{loading?'...':'Create'}</button>
          </form>
        </div>
        <div className="section">
          <h3>Identify Speaker</h3>
          <form onSubmit={handleIdentify} className="form">
            <input type="file" accept="audio/*" onChange={e=>setFile(e.target.files?.[0]||null)} />
            <button type="submit" disabled={loading}>{loading?'...':'Identify'}</button>
          </form>
        </div>
        {profiles.length>0 && <div className="section"><p><strong>Profiles:</strong> {profiles.join(', ')}</p></div>}
        {result && <div className={`result result-${result.type}`}>
          {result.type==='success' && <p>✓ {result.msg}</p>}
          {result.type==='error' && <p>✗ {result.msg}</p>}
          {result.type==='identify' && <div><p><strong>Winner:</strong> {result.data.winner}</p><p><strong>Cosine:</strong> {(result.data.cosine_scores[result.data.winner]*100).toFixed(1)}%</p></div>}
        </div>}
      </div>
      <div className="canvas-wrap">
        <Suspense fallback={null}>
          <Canvas camera={{ position: [0, 0, 4] }}>
            <ambientLight intensity={0.2} />
            <pointLight color="#ff00ff" position={[5, 5, 5]} intensity={2} />
            <VocalNebula analyzerData={analyzer} />
          </Canvas>
        </Suspense>
      </div>
    </div>
  )
}
