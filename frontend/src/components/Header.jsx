import { useNavigate, useLocation } from 'react-router-dom';
import { Home, BarChart3, ArrowRight, Search } from 'lucide-react';

/**
 * Header Component
 * 
 * Unified header for all pages.
 * Supports "back" navigation, page titles, and common actions.
 */
function Header({ 
    title, 
    subtitle, 
    showBack = false, 
    showSearchInfo = false,
    query = '',
    className = ''
}) {
    const navigate = useNavigate();
    const location = useLocation();

    const isHome = location.pathname === '/';

    return (
        <header className={`app-header ${className}`}>
            <div className="app-header-inner">
                {/* Right Side: Logo or Back + Info */}
                <div className="flex items-center gap-4">
                    {showBack && (
                        <button
                            onClick={() => navigate('/')}
                            className="btn-icon w-10 h-10 rounded-full hover:bg-slate-100 transition-colors duration-200 flex items-center justify-center text-slate-600 hover:text-primary"
                            title="العودة للرئيسية"
                        >
                            <ArrowRight size={22} strokeWidth={2} />
                        </button>
                    )}

                    {showSearchInfo ? (
                        <div className="flex items-center gap-3 hidden sm:flex">
                            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-amber-500 flex items-center justify-center text-white shadow-lg shadow-amber-400/20">
                                <Search size={18} strokeWidth={2.5} />
                            </div>
                            <div className="flex flex-col justify-center h-full">
                                <h1 className="text-sm font-bold text-slate-800 leading-tight">{title}</h1>
                                {subtitle && <p className="text-xs text-slate-500 truncate max-w-[200px] leading-tight mt-0.5">{subtitle}</p>}
                            </div>
                        </div>
                    ) : (
                        <div className="app-logo cursor-pointer" onClick={() => navigate('/')}>
                            <div className="app-logo-icon">
                                <img src="/logo.png" alt="Logo" />
                            </div>
                            <div className="app-logo-text text-right">
                                <h1>المكتبة الشاملة</h1>
                                <p>محرك بحث إسلامي شامل</p>
                            </div>
                        </div>
                    )}
                </div>

                {/* Left Side: Navigation / Actions */}
                <nav className="app-nav">
                    {!isHome && (
                         <button
                            onClick={() => navigate('/')}
                            className="btn-secondary text-sm font-semibold px-4 py-2 h-10 gap-2 hover:bg-slate-100 hover:border-slate-300 rounded-full transition-all duration-200 hidden sm:flex"
                        >
                            <Home size={18} />
                            <span>الرئيسية</span>
                        </button>
                    )}

                    <button
                        onClick={() => navigate('/stats')}
                        className={`btn-secondary text-sm font-semibold px-4 py-2 h-10 gap-2 hover:bg-slate-100 hover:border-slate-300 rounded-full transition-all duration-200 hidden sm:flex ${location.pathname === '/stats' ? 'bg-slate-100 border-slate-300' : ''}`}
                        title="إحصائيات المكتبة"
                    >
                        <BarChart3 size={18} />
                        <span>الإحصائيات</span>
                    </button>
                </nav>
            </div>
        </header>
    );
}

export default Header;
