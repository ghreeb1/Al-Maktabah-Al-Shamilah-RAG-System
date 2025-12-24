import { useState, useEffect, useCallback } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import SourceViewer from './SourceViewer';
import { Sparkles, Download, Loader2, BookOpen, AlertCircle } from 'lucide-react';
import Header from './Header';

/**
 * SearchResultsPage Component
 * 
 * Dedicated page for displaying search results with a modern, organized layout.
 */
function SearchResultsPage() {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const query = searchParams.get('q') || '';
    const topK = parseInt(searchParams.get('top_k') || '10');

    const [searchResults, setSearchResults] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [downloading, setDownloading] = useState(false);
    const [merging, setMerging] = useState(false);
    const [mergeError, setMergeError] = useState(null);
    const [mergedPages, setMergedPages] = useState(null);

    const performSearch = useCallback(async () => {
        setLoading(true);
        setError(null);
        setSearchResults(null);

        try {
            const response = await axios.post('/api/search', {
                query: query.trim(),
                top_k: topK
            });
            setSearchResults(response.data);
        } catch (err) {
            console.error('Search error:', err);
            setError(
                err.response?.data?.detail ||
                'عذراً، حدث خطأ أثناء الاتصال بالخادم. يرجى المحاولة مرة أخرى.'
            );
        } finally {
            setLoading(false);
        }
    }, [query, topK]);

    useEffect(() => {
        if (query) {
            performSearch();
        } else {
            navigate('/');
        }
    }, [query, topK, navigate, performSearch]);

    const mergeSources = async () => {
        if (!searchResults?.sources || searchResults.sources.length === 0) return;
        setMerging(true);
        setMergeError(null);
        setMergedPages(null);
        try {
            const sources_contents = searchResults.sources.map(s => s.content);
            const response = await axios.post('/api/merge_sources', {
                query: query.trim(),
                sources_contents,
                page_word_count: 512,
            });
            setMergedPages(response.data);
        } catch (err) {
            console.error('Merge error:', err);
            setMergeError(
                err.response?.data?.detail ||
                'عذراً، حدث خطأ أثناء دمج المصادر. يرجى المحاولة مرة أخرى.'
            );
        } finally {
            setMerging(false);
        }
    };

    const handleDownload = async () => {
        if (!searchResults) return;

        setDownloading(true);
        try {
            const response = await axios.post('/api/export/docx', {
                title: searchResults.query,
                content: searchResults.answer,
                sources: searchResults.sources.map(s => `[${s.book_name}] ${s.original_text}`)
            }, {
                responseType: 'blob'
            });

            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', `research_summary.docx`);
            document.body.appendChild(link);
            link.click();
            link.remove();
        } catch (err) {
            console.error("Export error:", err);
            alert("فشل تحميل الملف");
        } finally {
            setDownloading(false);
        }
    };

    return (
        <div className="min-h-screen bg-slate-50" dir="rtl">
            {/* Unified Header */}
            <Header
                title="نتائج البحث"
                subtitle={query}
                className="!sticky !top-0 !z-50 !bg-white !shadow-sm !backdrop-blur-none !border-b !border-slate-100" // Override fixed positioning
            />

            {/* Main Content - Centered Wrapper */}
            <main className="w-full min-h-screen pb-12 flex flex-col items-center bg-slate-50/50">

                {/* Loading State - Positioned below header */}
                {loading && (
                    <div className="text-center mt-24 mb-6 text-slate-600 animate-fade-in">
                        <div className="inline-flex items-center justify-center p-4 bg-white rounded-full shadow-sm mb-4">
                            <Loader2 size={32} className="animate-spin text-amber-500" />
                        </div>
                        <h2 className="text-xl font-bold text-slate-800 mb-1">جاري البحث...</h2>
                        <p className="text-sm text-slate-500">يتم تحليل المصادر للإجابة على: "{query}"</p>
                    </div>
                )}

                <div className="w-full max-w-3xl px-6 flex flex-col gap-8 mt-8">

                    {/* Error State */}
                    {error && !loading && (
                        <div className="w-full flex flex-col items-center justify-center py-12 bg-white rounded-2xl shadow border border-red-100 p-8 text-center mt-12">
                            <AlertCircle size={32} className="text-red-500 mb-4" />
                            <p className="text-slate-700 mb-6">{error}</p>
                            <button onClick={performSearch} className="btn-primary">إعادة المحاولة</button>
                        </div>
                    )}

                    {/* Results Content */}
                    {searchResults && !loading && (
                        <>
                            {/* 1. AI Answer Section */}
                            <section className="w-full bg-white rounded-2xl shadow p-6 md:p-8 border border-slate-100">
                                <div className="flex items-center justify-between mb-6 border-b border-slate-50 pb-4">
                                    <div className="flex items-center gap-3">
                                        <div className="w-10 h-10 rounded-lg bg-amber-100 flex items-center justify-center text-amber-600">
                                            <Sparkles size={20} />
                                        </div>
                                        <h2 className="text-lg font-bold text-slate-800">الخلاصة البحثية</h2>
                                    </div>
                                    <button
                                        onClick={handleDownload}
                                        disabled={downloading}
                                        className="text-slate-400 hover:text-amber-600 transition-colors"
                                        title="تحميل التقرير"
                                    >
                                        {downloading ? <Loader2 size={20} className="animate-spin" /> : <Download size={20} />}
                                    </button>
                                </div>

                                <div className="prose prose-lg max-w-none text-slate-700 leading-relaxed text-justify font-arabic whitespace-pre-line">
                                    {searchResults.answer}
                                </div>

                                <div className="mt-6 pt-4 border-t border-slate-50 text-xs text-slate-400 flex justify-between">
                                    <span>{searchResults.sources?.length || 0} مصدر</span>
                                    <span className="text-green-600 font-medium">موثق</span>
                                </div>
                            </section>

                            {/* 2. Sources Section - Vertical Stack */}
                            {searchResults.sources && searchResults.sources.length > 0 && (
                                <section className="w-full flex flex-col gap-8">
                                    <div className="flex items-center justify-between px-2">
                                        <h3 className="text-xl font-bold text-slate-800 flex items-center gap-3">
                                            <BookOpen size={24} className="text-slate-400" />
                                            المصادر
                                        </h3>
                                        <button
                                            onClick={mergeSources}
                                            disabled={merging}
                                            className="text-sm text-indigo-600 hover:bg-indigo-50 px-4 py-2 rounded-lg transition-colors flex items-center gap-2 font-semibold"
                                        >
                                            {merging && <Loader2 size={16} className="animate-spin" />}
                                            دمج وعرض
                                        </button>
                                    </div>

                                    <SourceViewer
                                        sources={searchResults.sources}
                                        query={searchResults.query}
                                    />

                                    {/* Merged Content Display if available */}
                                    {mergedPages?.pages && (
                                        <div className="bg-white rounded-xl shadow-md p-6 mt-6 border border-slate-100">
                                            <h3 className="font-bold mb-4">البحث المندمج</h3>
                                            {mergedPages.pages.map((p, i) => (
                                                <div key={i} className="mb-4 pb-4 border-b last:border-0 border-slate-50">
                                                    <p className="whitespace-pre-wrap leading-loose text-slate-700">{p}</p>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </section>
                            )}
                        </>
                    )}
                </div>
            </main>
        </div>
    );
}

export default SearchResultsPage;
