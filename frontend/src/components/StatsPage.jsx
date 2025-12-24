import { useState, useEffect } from 'react';
import axios from 'axios';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { BarChart3, Database, BookOpen, ArrowRight, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

/**
 * StatsPage Component
 * 
 * Visualizes database distribution statistics.
 */
function StatsPage() {
    const navigate = useNavigate();
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchStats();
    }, []);

    const fetchStats = async () => {
        try {
            const response = await axios.get('/api/stats/detailed');
            setStats(response.data);
        } catch (err) {
            console.error('Error fetching stats:', err);
            setError('فشل تحميل الإحصائيات');
        } finally {
            setLoading(false);
        }
    };

    const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d'];

    if (loading) {
        return (
            <div className="flex h-screen items-center justify-center bg-slate-50">
                <Loader2 size={40} className="animate-spin text-amber-500" />
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex h-screen items-center justify-center bg-slate-50">
                <p className="text-red-500 font-bold">{error}</p>
            </div>
        );
    }

    const hadithData = stats?.hadith_distribution || [];
    const totalHadiths = hadithData.reduce((acc, curr) => acc + curr.value, 0);
    const totalDocs = (stats?.chroma_distribution?.[0]?.value || 0) + totalHadiths;

    return (
        <div className="min-h-screen bg-slate-50" dir="rtl">
            {/* Header */}
            <header className="app-header shadow-sm bg-white/90 backdrop-blur-md sticky top-0 z-50">
                <div className="app-header-inner flex justify-between items-center h-16 max-w-7xl mx-auto px-4">
                    <div className="flex items-center gap-4">
                        <button
                            onClick={() => navigate('/')}
                            className="btn-icon w-10 h-10 rounded-full hover:bg-slate-100 flex items-center justify-center text-slate-600"
                        >
                            <ArrowRight size={22} />
                        </button>
                        <h1 className="text-xl font-bold text-slate-800 flex items-center gap-2">
                            <BarChart3 size={24} className="text-amber-500" />
                            <span>إحصائيات المكتبة</span>
                        </h1>
                    </div>
                </div>
            </header>

            <main className="py-12 px-4 max-w-7xl mx-auto space-y-8">
                {/* Summary Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex items-center gap-4">
                        <div className="w-16 h-16 rounded-full bg-blue-50 flex items-center justify-center text-blue-500">
                            <Database size={32} />
                        </div>
                        <div>
                            <p className="text-slate-500 text-sm font-medium">إجمالي المحتوى</p>
                            <p className="text-3xl font-bold text-slate-800">{totalDocs.toLocaleString()}</p>
                            <p className="text-xs text-green-500 mt-1">نص ومصدر</p>
                        </div>
                    </div>

                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex items-center gap-4">
                        <div className="w-16 h-16 rounded-full bg-emerald-50 flex items-center justify-center text-emerald-500">
                            <BookOpen size={32} />
                        </div>
                        <div>
                            <p className="text-slate-500 text-sm font-medium">الأحاديث النبوية</p>
                            <p className="text-3xl font-bold text-slate-800">{totalHadiths.toLocaleString()}</p>
                            <p className="text-xs text-slate-400 mt-1">من الكتب الستة</p>
                        </div>
                    </div>

                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex items-center gap-4">
                        <div className="w-16 h-16 rounded-full bg-amber-50 flex items-center justify-center text-amber-500">
                            <BarChart3 size={32} />
                        </div>
                        <div>
                            <p className="text-slate-500 text-sm font-medium">كتب المكتبة</p>
                            <p className="text-3xl font-bold text-slate-800">178,000+</p>
                            <p className="text-xs text-slate-400 mt-1">مقطع نصي مفهرس</p>
                        </div>
                    </div>
                </div>

                {/* Charts */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    {/* Hadith Distribution - Pie Chart */}
                    <div className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
                        <h3 className="text-xl font-bold text-slate-800 mb-6">توزيع الأحاديث الشريفة</h3>
                        <div className="h-[400px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={hadithData}
                                        cx="50%"
                                        cy="50%"
                                        labelLine={false}
                                        outerRadius={140}
                                        fill="#8884d8"
                                        dataKey="value"
                                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                    >
                                        {hadithData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                    <Legend />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    {/* Hadith Bar Chart */}
                    <div className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
                        <h3 className="text-xl font-bold text-slate-800 mb-6">عدد الأحاديث لكل كتاب</h3>
                        <div className="h-[400px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart
                                    data={hadithData}
                                    margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                                >
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                                    <XAxis dataKey="name" />
                                    <YAxis />
                                    <Tooltip cursor={{ fill: '#f8fafc' }} />
                                    <Bar dataKey="value" fill="#f59e0b" radius={[10, 10, 0, 0]} barSize={50} />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}

export default StatsPage;
