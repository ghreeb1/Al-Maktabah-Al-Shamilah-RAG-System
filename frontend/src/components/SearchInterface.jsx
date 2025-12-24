import { useState } from 'react';
import { Search, Loader2, Settings2, AlertCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

/**
 * SearchInterface Component
 * 
 * Clean search interface that navigates to results page.
 */
function SearchInterface() {
    const [query, setQuery] = useState('');
    const [topK, setTopK] = useState(10);
    const [loading, _setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [showSettings, setShowSettings] = useState(false);
    const navigate = useNavigate();

    const handleSearch = (e) => {
        e.preventDefault();

        if (!query.trim()) {
            setError('يرجى إدخال نص للبحث');
            return;
        }

        setError(null);
        // Navigate to search results page with query params
        navigate(`/search?q=${encodeURIComponent(query.trim())}&top_k=${topK}`);
    };

    const resetSearch = () => {
        setQuery('');
        setError(null);
    };

    return (
        <div className="w-full max-w-3xl mx-auto px-4 relative">
            <form onSubmit={handleSearch} className="flex flex-col items-center gap-5">

                {/* Search Input Container */}
                <div className="search-container w-full group">
                    <button
                        type="submit"
                        disabled={loading || !query.trim()}
                        className="btn-primary flex items-center gap-2 m-1 shrink-0 px-6 py-2.5"
                    >
                        {loading ? (
                            <Loader2 className="animate-spin" size={18} />
                        ) : (
                            <Search size={18} />
                        )}
                        <span>بحث</span>
                    </button>

                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="ابحث في المكتبة الشاملة..."
                        className="search-input"
                        disabled={loading}
                        dir="rtl"
                    />

                    {query && !loading && (
                        <button
                            type="button"
                            onClick={resetSearch}
                            className="w-8 h-8 flex items-center justify-center text-slate-400 hover:text-red-500 hover:bg-red-50 rounded-full mx-2 transition-all text-xl font-light"
                        >
                            ×
                        </button>
                    )}
                </div>

                {/* Settings Toggle */}
                <div className="flex flex-wrap items-center justify-center gap-3">
                    <button
                        type="button"
                        onClick={() => setShowSettings(!showSettings)}
                        className={`btn-secondary ${showSettings ? 'border-amber-400 text-amber-600 bg-amber-50' : ''}`}
                    >
                        <Settings2 size={16} />
                        <span>خيارات البحث</span>
                    </button>

                    <div className="badge badge-secondary">
                        <span>💡</span>
                        <span>استخدم كلمات دقيقة للحصول على نتائج أفضل</span>
                    </div>
                </div>

                {/* Settings Panel */}
                {showSettings && (
                    <div className="glass-card p-6 w-full max-w-lg animate-slide-up">
                        <div className="flex justify-between items-center mb-4">
                            <label className="text-sm font-bold text-slate-700">
                                عدد النتائج (Top K):
                                <span className="text-amber-600 font-mono mr-2 bg-amber-50 px-2 py-0.5 rounded">{topK}</span>
                            </label>
                        </div>

                        <input
                            type="range"
                            min="5"
                            max="50"
                            step="5"
                            value={topK}
                            onChange={(e) => setTopK(parseInt(e.target.value))}
                            className="slider-modern"
                            disabled={loading}
                        />

                        <div className="flex justify-between text-xs text-slate-400 mt-2 font-mono">
                            <span>5</span>
                            <span>25</span>
                            <span>50</span>
                        </div>

                        <p className="text-xs text-slate-500 mt-3 text-center">
                            زيادة عدد النتائج تعطي إجابة أشمل لكنها تستغرق وقتاً أطول
                        </p>
                    </div>
                )}

                {/* Error Message */}
                {error && (
                    <div className="flex items-center gap-3 bg-red-50 text-red-600 px-5 py-3 rounded-xl text-sm border border-red-100 animate-fade-in w-full max-w-lg">
                        <div className="w-8 h-8 rounded-lg bg-red-100 flex items-center justify-center flex-shrink-0">
                            <AlertCircle size={18} />
                        </div>
                        <span className="font-medium">{error}</span>
                    </div>
                )}
            </form>
        </div>
    );
}

export default SearchInterface;
