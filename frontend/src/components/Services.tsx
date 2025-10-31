import { Code, Palette, Search, Sparkles, Zap, BarChart } from 'lucide-react'

const services = [
  {
    icon: Search,
    title: 'Website Audit',
    description: 'Comprehensive analysis to identify MRR blockers and opportunities',
    price: '$2,000',
  },
  {
    icon: Code,
    title: 'Development',
    description: 'Optimized builds with CMS integration and seamless performance',
    price: '$1,000-$4,000',
  },
  {
    icon: Palette,
    title: 'Design & UX',
    description: 'Custom visuals and user experience that converts visitors',
    price: '$1,500-$5,000',
  },
  {
    icon: Sparkles,
    title: 'AI Solutions',
    description: 'Chatbots, personalization, and SEO automation for growth',
    price: '$500-$2,000',
  },
  {
    icon: Zap,
    title: 'Complete Revamp',
    description: 'End-to-end transformation with guaranteed results',
    price: '$5,000-$12,000',
  },
  {
    icon: BarChart,
    title: 'Ongoing Support',
    description: 'Quarterly tweaks and optimization for sustained growth',
    price: '$750-$2,000/mo',
  },
]

export default function Services() {
  return (
    <div className="relative py-24 px-4">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-4">
            Our Services
          </h2>
          <p className="text-xl text-slate-300 max-w-2xl mx-auto">
            Comprehensive solutions to transform your digital presence
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {services.map((service, index) => {
            const Icon = service.icon
            return (
              <div
                key={index}
                className="group bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-6 hover:bg-white/10 hover:border-white/20 transition-all duration-300 hover:scale-105"
              >
                <div className="bg-gradient-to-br from-blue-500 to-purple-500 w-12 h-12 rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">
                  {service.title}
                </h3>
                <p className="text-slate-400 mb-4 text-sm">
                  {service.description}
                </p>
                <div className="text-blue-400 font-semibold">
                  {service.price}
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
