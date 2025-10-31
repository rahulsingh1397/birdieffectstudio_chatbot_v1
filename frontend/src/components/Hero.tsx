import { Sparkles, ArrowRight } from 'lucide-react'

interface HeroProps {
  onOpenChat: () => void
}

export default function Hero({ onOpenChat }: HeroProps) {
  return (
    <div className="relative min-h-screen flex items-center justify-center px-4 overflow-hidden">
      {/* Animated background */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute w-96 h-96 bg-blue-500/20 rounded-full blur-3xl -top-48 -left-48 animate-pulse"></div>
        <div className="absolute w-96 h-96 bg-purple-500/20 rounded-full blur-3xl -bottom-48 -right-48 animate-pulse delay-1000"></div>
      </div>

      <div className="relative z-10 max-w-4xl mx-auto text-center">
        <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm border border-white/20 rounded-full px-4 py-2 mb-8 animate-fade-in">
          <Sparkles className="w-4 h-4 text-yellow-400" />
          <span className="text-sm text-white">Powered by Open-Source AI</span>
        </div>

        <h1 className="text-5xl md:text-7xl font-bold text-white mb-6 animate-slide-up">
          Transform Your Website
          <br />
          <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            Drive Real Results
          </span>
        </h1>

        <p className="text-xl text-slate-300 mb-12 max-w-2xl mx-auto animate-slide-up">
          Birdieffect Studios specializes in website revamps that optimize content placement
          for engagement, visibility, conversions, and MRR growth.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center animate-slide-up">
          <button
            onClick={onOpenChat}
            className="group bg-white hover:bg-slate-100 text-slate-900 px-8 py-4 rounded-full font-semibold transition-all duration-300 hover:scale-105 shadow-xl flex items-center justify-center gap-2"
          >
            Chat with AI Assistant
            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </button>
          <button
            onClick={onOpenChat}
            className="bg-white/10 hover:bg-white/20 backdrop-blur-sm border border-white/20 text-white px-8 py-4 rounded-full font-semibold transition-all duration-300"
          >
            Learn More
          </button>
        </div>

        <div className="mt-16 grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          <div className="animate-fade-in">
            <div className="text-3xl font-bold text-white mb-2">30%+</div>
            <div className="text-sm text-slate-400">Conversion Lift</div>
          </div>
          <div className="animate-fade-in delay-100">
            <div className="text-3xl font-bold text-white mb-2">150%</div>
            <div className="text-sm text-slate-400">Traffic Growth</div>
          </div>
          <div className="animate-fade-in delay-200">
            <div className="text-3xl font-bold text-white mb-2">24/7</div>
            <div className="text-sm text-slate-400">AI Support</div>
          </div>
          <div className="animate-fade-in delay-300">
            <div className="text-3xl font-bold text-white mb-2">5+</div>
            <div className="text-sm text-slate-400">Years Experience</div>
          </div>
        </div>
      </div>
    </div>
  )
}
