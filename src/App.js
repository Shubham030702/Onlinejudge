import { BrowserRouter as Router, Route, Routes, useLocation, Navigate } from 'react-router-dom';
import Navbar from './components/navbar';
import Login from './components/loginpage';
import Register from './components/registerpage';
import ProblemList from './components/home';
import './App.css'
import Problems from './components/problem';
import Profile from './components/Profile';
import Contest from './components/contest';
import ContestProblem from './components/contestProblem';
import ProblemDesc from './components/ProblemDesc';
import RegisterContest from './components/registerContest';
import Leaderboard from './components/Leaderboard';
import ContestUpdate from './components/contestUpdate';
import Chatbot from './components/Chatbot';
import ChatToast from './components/ChatToast';
import { useEffect, useState } from 'react';
import API_URL from './config';
function App() {
  const [Already,setAlready] = useState(false);

  useEffect(()=>{
    const isloggedin = async()=>{
      try{
        const response = await fetch(`${API_URL}/api/checkUser`,{
          method : 'GET',
          credentials : 'include'
        })
        const data = await response.json();
        if(data.Success){
          setAlready(true);
        }
        else{
          console.log(data.message)
        }
      }catch(err){
        console.log(err)
      }
    }
    isloggedin();
  },[])

  const location = useLocation();
  const hideChrome = location.pathname === '/' || location.pathname === '/signup';
  return (
    <>
      {!hideChrome && <Navbar />}
      {!hideChrome && location.pathname !== '/chat' && <ChatToast />}
      {location.pathname === '/' && Already && <Navigate to="/home" replace />}
      <Routes>
        <Route path='/signup' element={<Register />} />
        <Route path='/' element={<Login />} />
        <Route path='/home' element={<ProblemList />} />
        <Route path='/contest' element={<Contest />} />
        <Route path='/registerContest' element={<RegisterContest />} />
        <Route path='/contest/:id' element={<ContestProblem/>} />
        <Route path='/problems/:id' element={<Problems />} />
        <Route path='/problemdesc/:id' element={<ProblemDesc/>} />
        <Route path='/contestUpdate' element={<ContestUpdate/>} />
        <Route path='/profile' element={<Profile/>}/>
        <Route path='/Leaderboard' element={<Leaderboard/>}/>
        <Route path='/chat' element={<Chatbot/>}/>
      </Routes>
    </>
  );
}

export default function RootApp() {
  return (
    <Router>
      <App />
    </Router>
  );
}
