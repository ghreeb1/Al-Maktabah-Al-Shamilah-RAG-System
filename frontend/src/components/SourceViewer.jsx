import { useState } from 'react';
import { Book, FileText, Copy, Check, ChevronDown, ChevronUp, Database } from 'lucide-react';

/**
 * SourceViewer Component
 * 
 * Displays retrieved sources in a modern responsive grid layout.
 * Features:
 * - Grid layout (1 col mobile, 2 col desktop)
 * - Collapsible content for better space management
 * - Source type indicators (Book vs Hadith)
 * - Copy functionality
 * - Highlighted query terms
 */
function SourceViewer({ sources, query }) {
    const [copiedIndex, setCopiedIndex] = useState(null);
    const [expandedIndex, setExpandedIndex] = useState(null);

    const toggleExpand = (index) => {
        setExpandedIndex(expandedIndex === index ? null : index);
    };

    const copyToClipboard = (text, index, e) => {
        e.stopPropagation();
        navigator.clipboard.writeText(text);
        setCopiedIndex(index);
        setTimeout(() => setCopiedIndex(null), 2000);
    };

    const highlightText = (text, query) => {
        if (!query || !text) return text;

        const queryWords = query.trim().split(/\s+/).filter(w => w.length > 2);
        if (queryWords.length === 0) return text;

        const pattern = queryWords.join('|');
        const regex = new RegExp(`(${pattern})`, 'gi');
        const parts = text.split(regex);

        return parts.map((part, index) => {
            const isMatch = queryWords.some(word =>
                part.toLowerCase().includes(word.toLowerCase())
            );

            return isMatch ? (
                <span key={index} className="bg-yellow-200 text-yellow-900 px-0.5 rounded box-decoration-clone">
                    {part}
                </span>
            ) : (
                <span key={index}>{part}</span>
            );
        });
    };

    if (!sources || sources.length === 0) {
        return null;
    }

    return (
        <div className="w-full flex flex-col gap-8">
            {sources.map((source, index) => {
                const isExpanded = expandedIndex === index;
                const isHadith = source.type === 'hadith' || source.hadith_info;

                // Construct Display Title
                let displayTitle = source.book_name;
                if (isHadith && source.hadith_info) {
                    displayTitle = `${source.book_name} - ${source.hadith_info.chapter || ''}`;
                } else if (displayTitle === "Unknown") {
                    displayTitle = "مصدر غير محدد";
                }

                return (
                    <div
                        key={index}
                        onClick={() => toggleExpand(index)}
                        className={`
                            w-full bg-white rounded-2xl shadow hover:shadow-md transition-all duration-200 border border-slate-100 overflow-hidden cursor-pointer
                            ${isExpanded ? 'ring-2 ring-amber-400' : ''}
                        `}
                    >
                        {/* Header */}
                        <div className="px-6 py-5 md:px-8 flex items-start justify-between bg-white">
                            <div className="flex items-center gap-4">
                                <span className={`p-3 rounded-xl ${isHadith ? 'bg-emerald-50 text-emerald-600' : 'bg-blue-50 text-blue-600'}`}>
                                    {isHadith ? <Database size={20} /> : <Book size={20} />}
                                </span>
                                <div>
                                    <h4 className="font-bold text-slate-800 text-base">{displayTitle}</h4>
                                    <span className="text-sm text-slate-500 block mt-1">
                                        {isHadith ? (source.hadith_info?.hadith_number ? `حديث #${source.hadith_info.hadith_number}` : 'حديث') : 'كتاب'}
                                    </span>
                                </div>
                            </div>
                            <div className="flex items-center gap-3">
                                <button
                                    onClick={(e) => copyToClipboard(source.content, index, e)}
                                    className="p-2 text-slate-400 hover:text-green-600 transition-colors rounded-full hover:bg-slate-50"
                                >
                                    {copiedIndex === index ? <Check size={18} /> : <Copy size={18} />}
                                </button>
                                {isExpanded ? <ChevronUp size={20} className="text-slate-400" /> : <ChevronDown size={20} className="text-slate-400" />}
                            </div>
                        </div>

                        {/* Content */}
                        <div className={`px-6 pb-6 md:px-8 md:pb-8 pt-2 ${isExpanded ? 'block' : 'hidden'}`}>
                            <p className="text-slate-700 leading-loose text-justify font-arabic text-lg whitespace-pre-line border-t border-slate-100 pt-6">
                                {highlightText(source.content, query)}
                            </p>
                        </div>

                        {/* Preview (Collapsed) */}
                        {!isExpanded && (
                            <div className="px-6 pb-6 md:px-8 md:pb-8">
                                <p className="text-slate-500 text-base line-clamp-2 leading-relaxed font-arabic">
                                    {highlightText(source.content, query)}
                                </p>
                            </div>
                        )}
                    </div>
                );
            })}
        </div>
    );
}

export default SourceViewer;
