import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client';
import { BrowserRouter as Router, Routes, Route, HashRouter } from 'react-router-dom';

import ReactLogo from './assets/react.svg'
import '@ant-design/v5-patch-for-react-19'; 

import './global.css'

import './assets/font/font.css'
import './index.css'
import MainLayout from './Layouts/MainLayout.jsx'
import HomePage from './pages/homePage.jsx'
import { _config, IsAdmin } from './Model/GlobalData.js';
import UserinfoPage from './pages/userinfoPage.js';
import AboutPage from './pages/AboutPage.js';
import CommunityPage from './pages/communityPage.jsx'
import FavoritesPage from './pages/favoritesPage.jsx'
import ArticleDetailPage from './pages/articleDetailPage.jsx'
import CreateArticlePage from './pages/createArticlePage.jsx'
import EditArticlePage from './pages/editArticlePage.jsx'

createRoot(document.getElementById('app')).render(
  <>
      <HashRouter>
      <Routes>
        <Route path="*" element={<MainLayout />}>
          <Route index element={<HomePage />} />     
          <Route path="home" element={<HomePage />} /> 
          <Route path="community" element={<CommunityPage />} />
          <Route path="favorites" element={<FavoritesPage />} />
          <Route path="article/:id" element={<ArticleDetailPage />} />
          <Route path="create-article" element={<CreateArticlePage />} />
          <Route path="edit-article/:id" element={<EditArticlePage />} />
          <Route path="@me" element={<UserinfoPage/>} />
          <Route path="@about" element={<AboutPage/>} />
        </Route>
      </Routes>
    </HashRouter>
    </>
)
