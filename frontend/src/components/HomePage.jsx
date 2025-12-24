import { useNavigate } from 'react-router-dom';
import SearchInterface from './SearchInterface';
import { Bot, BookOpen } from 'lucide-react';
import Header from './Header';

/**
 * HomePage Component
 * 
 * The main landing page with search functionality.
 */
function HomePage() {
    const navigate = useNavigate();

    return (
        <div className="min-h-screen bg-white">
            {/* Header */}
            <Header />

            {/* Main Content */}
            <main className="pt-20 pb-12 px-4">
                {/* Hero Section */}
                <div className="min-h-[85vh] flex flex-col justify-center items-center -mt-16">
                    {/* Hero Title */}
                    <div className="text-center mb-12 animate-fade-in">
                        <div className="inline-flex items-center gap-2 bg-amber-50 text-amber-700 px-4 py-2 rounded-full text-sm font-semibold mb-6 border border-amber-100">
                            <BookOpen size={16} />
                            <span>أكثر من 10,000 كتاب ومرجع</span>
                        </div>

                        <h2 className="text-4xl md:text-6xl font-black text-slate-900 mb-4 tracking-tight leading-tight">
                            ابحث في{' '}
                            <span className="text-gradient-gold">التراث الإسلامي</span>
                        </h2>

                        <p className="text-lg text-slate-500 font-medium max-w-xl mx-auto">
                            استخدم الذكاء الاصطناعي للبحث في آلاف الكتب والمراجع الإسلامية
                        </p>
                    </div>

                    {/* Search Interface */}
                    <SearchInterface />

                    {/* Quick Actions */}
                    <div className="flex flex-wrap justify-center gap-3 mt-8 animate-fade-in">
                        <button
                            onClick={() => navigate('/assistant')}
                            className="flex items-center gap-2 px-5 py-2.5 bg-slate-900 text-white rounded-full text-sm font-semibold hover:bg-slate-800 transition-all shadow-lg shadow-slate-900/20"
                        >
                            <Bot size={18} />
                            <span>المساعد الذكي</span>
                        </button>
                    </div>
                </div>
            </main>

            {/* Footer */}
            <footer className="fixed bottom-0 left-0 w-full py-6 text-center bg-gradient-to-t from-white via-white to-transparent">
                <p className="text-slate-400 text-sm">
                    © 2024 المكتبة الشاملة الذكية
                </p>
            </footer>
        </div>
    );
}

export default HomePage;
