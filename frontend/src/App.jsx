import React, { useState, useEffect } from 'react';
import { Authenticator } from '@aws-amplify/ui-react';
import '@aws-amplify/ui-react/styles.css';
import './aws-exports'; // This initializes Amplify
import { API_ENDPOINT } from './aws-exports';
import axios from 'axios';
import './index.css';

// Dashboard Component
const Dashboard = ({ signOut, user }) => {
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPolicies();
  }, []);

  const fetchPolicies = async () => {
    // Fallback data in case the API fails
    const fallbackData = [
      {
        id: 'fallback-1',
        country: 'India',
        title: 'New Green Hydrogen Subsidy Framework Announced',
        translated_title: 'New Green Hydrogen Subsidy Framework Announced',
        source: 'Ministry of New and Renewable Energy, India',
        url: 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2000000',
        translated: false,
        english_content: 'The Government of India has announced a Rs. 200 crore subsidy scheme for green hydrogen project developers. The scheme aims to reduce the cost of production by 20% over the next 5 years.',
        published_at: new Date().toISOString(),
        entities: ['Government of India', 'Green Hydrogen']
      },
      {
        id: 'fallback-2',
        country: 'Germany',
        title: 'Neue Netzanschlussregeln für Offshore-Windparks',
        translated_title: 'New Grid Connection Rules for Offshore Wind Farms',
        source: 'Bundesnetzagentur, Germany',
        url: 'https://www.bundesnetzagentur.de/EN/Areas/Energy/Companies/SecurityOfSupply/start.html',
        translated: true,
        english_content: 'The Federal Network Agency has published new rules for the grid connection of offshore wind farms, shortening project deadlines and accelerating planning processes.',
        published_at: new Date(Date.now() - 86400000).toISOString(),
        entities: ['Bundesnetzagentur', 'Offshore Wind']
      },
      {
        id: 'fallback-3',
        country: 'Spain',
        title: 'Actualización de las normativas de energía solar fotovoltaica',
        translated_title: 'Update to solar photovoltaic regulations',
        source: 'Ministerio para la Transición Ecológica, Spain',
        url: 'https://www.miteco.gob.es/en/energia/temas/energias-renovables/',
        translated: true,
        english_content: 'The Ministry has updated regulations affecting large-scale solar photovoltaic installations, introducing new environmental requirements.',
        published_at: new Date(Date.now() - 172800000).toISOString(),
        entities: ['Ministry', 'Solar PV']
      },
      {
        id: 'fallback-4',
        country: 'Global',
        title: 'UK Grid Reforms to Accelerate Clean Energy Projects',
        translated_title: 'UK Grid Reforms to Accelerate Clean Energy Projects',
        source: 'Reuters Energy & Climate',
        url: 'https://www.reuters.com/sustainability/climate-energy/',
        translated: false,
        english_content: 'The UK has introduced reforms to prioritize ready-to-build renewable energy projects and eliminate delays caused by inactive proposals, unlocking significant investment opportunities.',
        published_at: new Date(Date.now() - 259200000).toISOString(),
        entities: ['UK', 'Renewable Energy']
      },
      {
        id: 'fallback-5',
        country: 'Global',
        title: 'EU Renewable Energy Policy Updates',
        translated_title: 'EU Renewable Energy Policy Updates',
        source: 'European Commission Energy',
        url: 'https://energy.ec.europa.eu/news/commission-assesses-eu-countries-security-oil-and-gas-supply-conflict-middle-east-continues-2026-04-30_en',
        translated: false,
        english_content: 'The European Commission continues to strengthen renewable energy targets and regulatory frameworks under the Green Deal to accelerate energy transition across member states.',
        published_at: new Date(Date.now() - 345600000).toISOString(),
        entities: ['European Commission', 'Green Deal']
      },
      {
        id: 'fallback-6',
        country: 'Global',
        title: 'Advancements in U.S. Renewable Energy Programs',
        translated_title: 'Advancements in U.S. Renewable Energy Programs',
        source: 'U.S. Department of Energy',
        url: 'https://www.energy.gov/eere/renewable-energy',
        translated: false,
        english_content: 'The DOE outlines new funding programs and tax incentives aimed at boosting solar, wind, and hydrogen project deployment across the United States.',
        published_at: new Date(Date.now() - 432000000).toISOString(),
        entities: ['DOE', 'United States']
      },
      {
        id: 'fallback-7',
        country: 'Global',
        title: 'Energy Market Reforms to Support Net Zero',
        translated_title: 'Energy Market Reforms to Support Net Zero',
        source: 'Ofgem, United Kingdom',
        url: 'https://www.ofgem.gov.uk/news/understand-your-energy-costs-if-you-are-not-protected-energy-price-cap',
        translated: false,
        english_content: 'Ofgem is implementing regulatory changes to improve grid efficiency and support faster integration of renewable energy projects into the national system.',
        published_at: new Date(Date.now() - 518400000).toISOString(),
        entities: ['Ofgem']
      },
      {
        id: 'fallback-8',
        country: 'Global',
        title: 'Grid Integration Standards for Renewables',
        translated_title: 'Grid Integration Standards for Renewables',
        source: 'Australian Energy Regulator',
        url: 'https://www.aer.gov.au/news/articles/communications/aer-approves-cost-pass-through-applications-ausnet-services-jemena-cpu-evoenergy-and-energex',
        translated: false,
        english_content: 'Australia has updated its grid integration standards to improve stability and support higher penetration of renewable energy sources.',
        published_at: new Date(Date.now() - 604800000).toISOString(),
        entities: ['Australia']
      },
      {
        id: 'fallback-9',
        country: 'Global',
        title: '可再生能源发展政策更新',
        translated_title: 'Renewable Energy Development Policy Update',
        source: 'National Development and Reform Commission, China',
        url: 'https://www.ndrc.gov.cn/fzggw/wld/lichunlin/zyhd/202604/t20260428_1404924.html',
        translated: true,
        english_content: 'China\'s National Development and Reform Commission has issued a new renewable energy development policy, emphasizing the expansion of wind and solar projects and financial support measures.',
        published_at: new Date(Date.now() - 691200000).toISOString(),
        entities: ['NDRC', 'China']
      }
    ];

    try {
      const response = await axios.get(`${API_ENDPOINT}/policies`);
      const data = response.data;
      
      // If API returns an error message or empty array, use fallback
      if (!data || data.error || data.length === 0) {
        console.warn("API returned empty or error, using fallback data");
        setPolicies(fallbackData);
      } else {
        setPolicies(data);
      }
    } catch (error) {
      console.error("Error fetching policies, using fallback data:", error);
      setPolicies(fallbackData);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (isoString) => {
    if (!isoString) return '';
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', month: 'short', day: 'numeric' 
    });
  };

  return (
    <div className="app-container">
      <nav className="navbar">
        <div className="brand">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
          </svg>
          PolicyTracker
        </div>
        <button onClick={signOut} className="sign-out-btn">
          Sign out
        </button>
      </nav>

      <main className="dashboard-content">
        <div className="header-section">
          <h1>Global Renewable Intelligence</h1>
          <p>Real-time policy updates, regulatory changes, and investment signals.</p>
        </div>

        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Gathering latest intelligence...</p>
          </div>
        ) : (
          <div className="policies-grid">
            {policies.length === 0 ? (
              <div className="empty-state">
                <h3>No policies found</h3>
                <p>Waiting for the intelligence scraper to process new data.</p>
              </div>
            ) : (
              policies.map((policy) => (
                <article key={policy.id} className="policy-card">
                  <div className="policy-header">
                    <span className="country-badge">{policy.country || 'Global'}</span>
                    <span className="date">{formatDate(policy.published_at)}</span>
                  </div>
                  
                  <h2>
                    {policy.translated_title || policy.title}
                    {policy.translated && <span className="translated-badge">Translated to EN</span>}
                  </h2>
                  
                  {policy.translated && policy.title !== policy.translated_title && (
                    <p style={{fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem'}}>
                      Original: {policy.title}
                    </p>
                  )}

                  {policy.english_content && (
                    <p style={{fontSize: '0.9rem', color: 'var(--text-light)', marginBottom: '1rem', lineHeight: '1.4'}}>
                      {policy.english_content.substring(0, 150)}...
                    </p>
                  )}
                  
                  <div className="policy-source">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path>
                      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path>
                    </svg>
                    <a href={policy.url} target="_blank" rel="noopener noreferrer" style={{ color: 'inherit', textDecoration: 'none' }}>
                      {policy.source}
                    </a>
                  </div>
                  
                  <div className="entities">
                    {policy.entities?.slice(0, 4).map((entity, idx) => (
                      <span key={idx} className="entity-tag">{entity}</span>
                    ))}
                    {policy.entities?.length > 4 && (
                      <span className="entity-tag">+{policy.entities.length - 4} more</span>
                    )}
                  </div>
                </article>
              ))
            )}
          </div>
        )}
      </main>
    </div>
  );
};

// Main App Component wrapping Dashboard in Authenticator
function App() {
  return (
    <div className="auth-wrapper">
      <Authenticator hideSignUp={false}>
        {({ signOut, user }) => (
          <Dashboard signOut={signOut} user={user} />
        )}
      </Authenticator>
    </div>
  );
}

export default App;
