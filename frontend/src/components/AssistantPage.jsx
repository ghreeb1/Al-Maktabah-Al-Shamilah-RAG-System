import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Send, User, Bot, Loader2, Copy, Check } from 'lucide-react';
import Header from './Header';

/**
 * AssistantPage Component
 * 
 * Smart assistant chat interface with unified design.
 */
function AssistantPage() {
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: 'أهلاً بك. أنا مساعدك البحثي الخاص بالمكتبة الشاملة. يمكنني البحث في آلاف الكتب لاستخراج الأقوال الفقهية، وتفسير الآيات، وشرح الأحاديث.\n\nتفضل بطرح سؤالك.'
        }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [copiedIndex, setCopiedIndex] = useState(null);
    const messagesEndRef = useRef(null);
    const navigate = useNavigate();

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const copyToClipboard = (text, index) => {
        navigator.clipboard.writeText(text);
        setCopiedIndex(index);
        setTimeout(() => setCopiedIndex(null), 2000);
    };

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim() || loading) return;

        const userMessage = { role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setLoading(true);

        try {
            const response = await fetch('/api/chat_assistant', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: input.trim() })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'حدث خطأ في الاتصال');
            }

            const data = await response.json();
            const botMessage = {
                role: 'assistant',
                content: data.response
            };
            setMessages(prev => [...prev, botMessage]);
        } catch (error) {
            console.error('Chat error:', error);
            const errorMessage = {
                role: 'assistant',
                content: `عذراً، حدث خطأ: ${error.message}`,
                isError: true
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="chat-container" dir="rtl">
            {/* Header */}
            <Header
                showBack={true}
                showSearchInfo={true}
                title="المساعد الذكي"
                subtitle="يبحث في المكتبة الشاملة"
            />

            {/* Chat Messages */}
            <div className="chat-messages pt-24">
                <div className="w-full px-6 space-y-6">
                    {messages.map((msg, index) => {
                        const isUser = msg.role === 'user';
                        return (
                            <div key={index} className={`flex gap-3 group ${isUser ? 'justify-end' : 'justify-start'}`}>
                                {/* Bot Avatar */}
                                {!isUser && (
                                    <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-amber-500 flex items-center justify-center shrink-0 shadow-lg shadow-amber-400/20 mt-1">
                                        <Bot size={18} className="text-white" />
                                    </div>
                                )}

                                <div className="flex flex-col gap-1.5 max-w-[85%] sm:max-w-[75%]">
                                    {/* Message Bubble */}
                                    <div className={`chat-bubble ${isUser ? 'chat-bubble-user' : 'chat-bubble-assistant'} 
                                        ${msg.isError ? 'bg-red-50 text-red-600 border-red-100' : ''}`}>
                                        <div className="whitespace-pre-wrap">{msg.content}</div>
                                    </div>

                                    {/* Copy Button for Bot Messages */}
                                    {!isUser && !msg.isError && (
                                        <div className="flex items-center gap-2 px-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                            <button
                                                onClick={() => copyToClipboard(msg.content, index)}
                                                className="flex items-center gap-1 text-xs text-slate-400 hover:text-slate-600 p-1 rounded transition-colors"
                                            >
                                                {copiedIndex === index ? (
                                                    <>
                                                        <Check size={12} />
                                                        <span>تم النسخ</span>
                                                    </>
                                                ) : (
                                                    <>
                                                        <Copy size={12} />
                                                        <span>نسخ</span>
                                                    </>
                                                )}
                                            </button>
                                        </div>
                                    )}
                                </div>

                                {/* User Avatar */}
                                {isUser && (
                                    <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-slate-700 to-slate-800 flex items-center justify-center shrink-0 shadow-lg mt-1">
                                        <User size={16} className="text-white" />
                                    </div>
                                )}
                            </div>
                        );
                    })}

                    {/* Loading Indicator */}
                    {loading && (
                        <div className="flex gap-3">
                            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-amber-500 flex items-center justify-center shadow-lg shadow-amber-400/20">
                                <Loader2 size={16} className="animate-spin text-white" />
                            </div>
                            <div className="chat-bubble chat-bubble-assistant">
                                <div className="flex items-center gap-1.5">
                                    <span className="w-2 h-2 bg-amber-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                                    <span className="w-2 h-2 bg-amber-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                                    <span className="w-2 h-2 bg-amber-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                                </div>
                            </div>
                        </div>
                    )}
                    <div ref={messagesEndRef} />
                </div>
            </div>

            {/* Input Area */}
            <div className="chat-input-container">
                <div className="w-full px-6">
                    <div className="chat-input-wrapper">
                        <textarea
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={(e) => {
                                if (e.key === 'Enter' && !e.shiftKey) {
                                    e.preventDefault();
                                    handleSend(e);
                                }
                            }}
                            placeholder="اكتب سؤالك هنا..."
                            className="chat-input"
                            rows={1}
                            disabled={loading}
                        />
                        <button
                            onClick={handleSend}
                            disabled={!input.trim() || loading}
                            className={`chat-send-btn ${input.trim() ? 'active' : 'inactive'}`}
                        >
                            <Send size={20} className={input.trim() ? '-rotate-90' : 'rotate-90'} />
                        </button>
                    </div>

                    <div className="text-center mt-3">
                        <p className="text-xs text-slate-400">
                            يستند المساعد إلى مصادر المكتبة الشاملة • اضغط Enter للإرسال
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default AssistantPage;