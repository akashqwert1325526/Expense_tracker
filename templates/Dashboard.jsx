import React, { useState } from 'react';
import { 
  LayoutDashboard, 
  Wallet, 
  PieChart, 
  Settings, 
  Bell, 
  Search, 
  Plus, 
  ArrowUpRight, 
  ArrowDownLeft, 
  TrendingUp,
  MoreVertical,
  CreditCard,
  X,
  BarChart3,
  ShieldCheck,
  LogOut,
  Moon,
  Briefcase,
  Target,
  Zap,
  FileText,
  ChevronRight,
  Filter
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer, 
  BarChart,
  Bar,
  PieChart as RePie, 
  Pie, 
  Cell 
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

const data = [
  { name: 'Mon', value: 400 },
  { name: 'Tue', value: 300 },
  { name: 'Wed', value: 600 },
  { name: 'Thu', value: 800 },
  { name: 'Fri', value: 500 },
  { name: 'Sat', value: 900 },
  { name: 'Sun', value: 1100 },
];

const comparativeData = [
  { name: 'Jan', income: 4000, expense: 2400 },
  { name: 'Feb', income: 3000, expense: 1398 },
  { name: 'Mar', income: 2000, expense: 9800 },
  { name: 'Apr', income: 2780, expense: 3908 },
  { name: 'May', income: 1890, expense: 4800 },
  { name: 'Jun', income: 2390, expense: 3800 },
  { name: 'Jul', income: 3490, expense: 4300 },
];

const categories = [
  { name: 'Food', value: 45, color: '#8B5CF6' },
  { name: 'Rent', value: 30, color: '#06B6D4' },
  { name: 'Entertainment', value: 15, color: '#EC4899' },
  { name: 'Others', value: 10, color: '#64748B' },
];

const transactions = [
  { id: 1, name: 'Apple Store', date: '24 May, 2024', amount: -999.00, status: 'Completed', category: 'Tech' },
  { id: 2, name: 'Monthly Salary', date: '22 May, 2024', amount: 4500.00, status: 'Completed', category: 'Salary' },
  { id: 3, name: 'Starbucks', date: '20 May, 2024', amount: -12.50, status: 'Pending', category: 'Food' },
  { id: 4, name: 'Apt Rent', date: '18 May, 2024', amount: -1800.00, status: 'Completed', category: 'Housing' },
];

const budgets = [
  { name: 'Food & Dining', progress: 65, color: 'from-violet-500 to-indigo-500' },
  { name: 'Shopping', progress: 42, color: 'from-cyan-500 to-blue-500' },
  { name: 'Travel', progress: 12, color: 'from-rose-500 to-pink-500' },
  { name: 'Entertainment', progress: 88, color: 'from-orange-500 to-amber-500' },
];

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const greeting = new Date().getHours() < 12 ? 'Good Morning' : new Date().getHours() < 18 ? 'Good Afternoon' : 'Good Evening';

  return (
    <div className="flex min-h-screen bg-[#0A0A0A] text-white font-sans selection:bg-violet-500/30">
      {/* Sidebar */}
      <aside className="w-72 border-r border-white/5 bg-black/20 backdrop-blur-2xl flex flex-col fixed h-full z-50">
        <div className="flex items-center gap-3 p-8 mb-4">
          <div className="p-2 bg-gradient-to-br from-violet-600 to-cyan-500 rounded-xl shadow-lg shadow-violet-500/20">
            <LayoutDashboard size={24} className="text-white" />
          </div>
          <span className="font-bold text-2xl tracking-tight bg-gradient-to-r from-white to-white/60 bg-clip-text text-transparent">SpendWise</span>
        </div>

        <nav className="flex-1 px-4 space-y-1">
          {[
            { name: 'Dashboard', icon: LayoutDashboard },
            { name: 'Transactions', icon: Wallet },
            { name: 'Analytics', icon: PieChart },
            { name: 'Budgets', icon: Target },
            { name: 'Reports', icon: FileText },
            { name: 'Investments', icon: Briefcase },
            { name: 'Cards', icon: CreditCard },
            { name: 'Settings', icon: Settings },
          ].map((item) => (
            <button
              key={item.name}
              onClick={() => setActiveTab(item.name)}
              className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-2xl transition-all duration-300 group ${
                activeTab === item.name 
                ? 'bg-white/5 text-violet-400 border border-white/10 shadow-[0_0_20px_rgba(139,92,246,0.1)]' 
                : 'text-zinc-500 hover:text-zinc-200 hover:bg-white/[0.02]'
              }`}
            >
              <item.icon size={18} className={`${activeTab === item.name ? 'text-violet-400' : 'group-hover:scale-110 transition-transform'}`} />
              <span className="font-semibold text-[14px]">{item.name}</span>
            </button>
          ))}
        </nav>

        <div className="p-6 border-t border-white/5 space-y-4">
          <button className="w-full flex items-center gap-3 px-4 py-3 text-zinc-500 hover:text-rose-400 transition-colors">
            <LogOut size={18} />
            <span className="font-semibold text-sm">Logout</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="ml-72 flex-1 p-10 max-w-[1600px] mx-auto">
        {/* Top Nav */}
        <header className="flex justify-between items-center mb-10 sticky top-0 z-40 bg-[#0A0A0A]/80 backdrop-blur-md py-4">
          <div className="relative w-full max-w-lg">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
            <input 
              type="text" 
              placeholder="Search anything..." 
              className="w-full bg-zinc-900/50 border border-white/5 rounded-2xl py-3 pl-12 pr-4 focus:outline-none focus:ring-2 focus:ring-violet-500/20 focus:border-violet-500/50 transition-all text-sm"
            />
          </div>
          <div className="flex items-center gap-6">
            <button className="text-zinc-400 hover:text-white transition-colors relative">
              <Bell size={22} />
              <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-rose-500 rounded-full border-2 border-[#0A0A0A]" />
            </button>
            <button className="text-zinc-400 hover:text-white transition-colors">
              <Moon size={22} />
            </button>
            <div className="flex items-center gap-3 pl-4 border-l border-white/10">
              <div className="text-right hidden sm:block">
                <p className="text-sm font-bold">Alex Rivera</p>
                <p className="text-[10px] text-zinc-500 font-bold uppercase tracking-widest">Premium Plan</p>
              </div>
              <div className="h-12 w-12 rounded-2xl bg-gradient-to-tr from-violet-600 to-indigo-500 border-2 border-white/10 shadow-xl cursor-pointer hover:scale-105 transition-transform" />
            </div>
          </div>
        </header>

        {/* Hero Section */}
        <motion.section 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="relative overflow-hidden bg-[#171717] border border-white/5 rounded-[32px] p-10 mb-10 group"
        >
          <div className="absolute top-0 right-0 w-96 h-96 bg-violet-600/10 blur-[120px] rounded-full -mr-20 -mt-20 group-hover:bg-violet-600/20 transition-all duration-700" />
          <div className="absolute bottom-0 left-0 w-64 h-64 bg-cyan-500/5 blur-[80px] rounded-full -ml-10 -mb-10" />
          
          <div className="relative z-10 flex flex-col md:flex-row justify-between items-center gap-8">
            <div className="space-y-4 text-center md:text-left">
              <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/5 border border-white/10 text-xs font-bold text-violet-400 uppercase tracking-widest">
                <ShieldCheck size={14} /> Account Verified
              </div>
              <h1 className="text-4xl md:text-5xl font-black tracking-tight leading-none">
                {greeting}, <span className="text-transparent bg-clip-text bg-gradient-to-r from-white to-zinc-500">Alex.</span>
              </h1>
              <p className="text-zinc-400 max-w-md text-lg font-medium leading-relaxed">
                Your wealth increased by <span className="text-emerald-400 font-bold">12.4%</span> this month. You're on track to reach your car goal by October.
              </p>
              <div className="flex flex-wrap gap-4 pt-4 justify-center md:justify-start">
                <button onClick={() => setIsModalOpen(true)} className="px-8 py-3.5 bg-white text-black font-black rounded-2xl hover:bg-zinc-200 transition-colors shadow-lg shadow-white/10 active:scale-95">
                  Add Transaction
                </button>
                <button className="px-8 py-3.5 bg-zinc-800 text-white font-black rounded-2xl border border-white/5 hover:bg-zinc-700 transition-all active:scale-95">
                  View Insights
                </button>
              </div>
            </div>
            
            {/* Total Balance Card */}
            <div className="w-full max-w-xs bg-black/40 backdrop-blur-xl border border-white/10 rounded-3xl p-8 shadow-2xl relative overflow-hidden">
              <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-violet-600 to-cyan-500" />
              <p className="text-zinc-500 text-xs font-black uppercase tracking-widest mb-2 text-center md:text-left">Primary Balance</p>
              <h2 className="text-4xl font-black mb-6 tracking-tight text-center md:text-left">₹48,290.00</h2>
              <div className="flex items-center justify-between gap-4">
                <div className="h-10 w-24">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={data.slice(0, 5)}>
                      <Area type="monotone" dataKey="value" stroke="#8B5CF6" fill="transparent" strokeWidth={2} />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
                <div className="text-right">
                  <p className="text-emerald-400 text-xs font-black">+8.2%</p>
                  <p className="text-[10px] text-zinc-500 font-bold uppercase">vs last week</p>
                </div>
              </div>
            </div>
          </div>
        </motion.section>

        {/* Quick Actions */}
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-10">
          {[
            { label: 'Add Expense', icon: Plus, color: 'bg-violet-600 shadow-violet-600/20' },
            { label: 'Analytics', icon: BarChart3, color: 'bg-cyan-600 shadow-cyan-600/20' },
            { label: 'Reports', icon: FileText, color: 'bg-indigo-600 shadow-indigo-600/20' },
            { label: 'Budgeting', icon: Target, color: 'bg-rose-600 shadow-rose-600/20' },
          ].map((item, i) => (
            <motion.button
              whileHover={{ y: -5, scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              key={item.label}
              className="flex items-center gap-4 p-4 bg-[#171717] border border-white/5 rounded-2xl transition-all group relative overflow-hidden"
            >
              <div className={`p-3 rounded-xl text-white ${item.color} shadow-lg group-hover:scale-110 transition-transform`}>
                <item.icon size={20} />
              </div>
              <span className="font-bold text-sm">{item.label}</span>
              <div className="ml-auto opacity-0 group-hover:opacity-100 transition-opacity">
                <ChevronRight size={16} className="text-zinc-500" />
              </div>
            </motion.button>
          ))}
        </section>

        {/* Monthly Overview Cards */}
        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
          {[
            { label: 'Monthly Income', value: '₹12,500', trend: '+14%', icon: ArrowUpRight, color: 'text-emerald-400' },
            { label: 'Monthly Expenses', value: '₹4,280', trend: '+2.1%', icon: ArrowDownLeft, color: 'text-rose-400' },
            { label: 'Savings Rate', value: '64.2%', trend: '+8.4%', icon: TrendingUp, color: 'text-cyan-400' },
            { label: 'Transactions', value: '142', trend: '-12%', icon: BarChart3, color: 'text-violet-400' },
          ].map((card, i) => (
            <motion.div 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              whileHover={{ y: -5 }}
              key={card.label} 
              className="bg-[#171717] border border-white/5 p-8 rounded-[28px] relative overflow-hidden group shadow-xl"
            >
              <div className={`absolute -right-4 -top-4 w-24 h-24 rounded-full blur-3xl opacity-0 group-hover:opacity-20 transition-opacity duration-500 bg-current ${card.color}`} />
              <div className="flex justify-between items-start mb-4">
                <div className={`p-3 bg-white/5 rounded-2xl ${card.color} border border-white/10`}>
                  <card.icon size={22} />
                </div>
                <span className={`text-xs font-black ${card.trend.startsWith('+') ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {card.trend}
                </span>
              </div>
              <p className="text-xs font-black text-zinc-500 uppercase tracking-widest mb-1">{card.label}</p>
              <h3 className="text-3xl font-black tracking-tight">{card.value}</h3>
            </motion.div>
          ))}
        </section>

        {/* Analytics Section */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 mb-10">
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="lg:col-span-8 bg-[#171717] border border-white/5 p-8 rounded-[32px] shadow-xl"
          >
            <div className="flex justify-between items-center mb-6">
              <div>
                <h3 className="font-black text-xl tracking-tight">Financial Trends</h3>
                <p className="text-xs text-zinc-500 font-bold uppercase tracking-widest mt-1">Income vs Expense Analytics</p>
              </div>
              <div className="flex gap-2">
                <button className="p-2.5 bg-white/5 rounded-xl border border-white/10 text-zinc-400 hover:text-white transition-all"><Filter size={16}/></button>
                <button className="p-2.5 bg-violet-600 rounded-xl shadow-lg shadow-violet-600/20 text-white"><BarChart3 size={16}/></button>
              </div>
            </div>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={comparativeData}>
                  <CartesianGrid strokeDasharray="0" vertical={false} stroke="#27272A" />
                  <XAxis 
                    dataKey="name" 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: '#71717A', fontSize: 11, fontWeight: 'bold' }} 
                  />
                  <YAxis 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: '#71717A', fontSize: 11, fontWeight: 'bold' }} 
                  />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#171717', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.1)', fontWeight: 'bold' }}
                  />
                  <Line 
                    type="monotone" dataKey="income" stroke="#10B981" strokeWidth={3} dot={false} 
                  />
                  <Line 
                    type="monotone" dataKey="expense" stroke="#8B5CF6" strokeWidth={3} dot={false} 
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </motion.div>

          {/* Category Structure */}
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="lg:col-span-4 bg-[#171717] border border-white/5 p-8 rounded-[32px] shadow-xl"
          >
            <h3 className="font-black text-xl tracking-tight mb-8">Category Mix</h3>
            <div className="h-64 mb-8">
              <ResponsiveContainer width="100%" height="100%">
                <RePie>
                  <Pie data={categories} innerRadius={70} outerRadius={90} paddingAngle={10} dataKey="value">
                    {categories.map((entry, index) => <Cell key={`cell-${index}`} fill={entry.color} strokeWidth={0} />)}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: '#171717', borderRadius: '16px', border: 'none', fontWeight: 'bold' }} />
                </RePie>
              </ResponsiveContainer>
            </div>
            <div className="space-y-4">
              {categories.map((cat) => (
                <div key={cat.name} className="flex items-center justify-between group cursor-default">
                  <div className="flex items-center gap-3">
                    <div className="w-2.5 h-2.5 rounded-full group-hover:scale-150 transition-transform" style={{ backgroundColor: cat.color }} />
                    <span className="text-sm font-bold text-zinc-400 group-hover:text-white transition-colors">{cat.name}</span>
                  </div>
                  <span className="text-sm font-black tracking-tight">{cat.value}%</span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>

        {/* Transactions & Budgets Section */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 mb-10">
          {/* Recent Activity Table */}
          <div className="lg:col-span-8 bg-[#171717] border border-white/5 rounded-[32px] shadow-xl overflow-hidden">
            <div className="p-8 border-b border-white/5 flex justify-between items-center bg-white/[0.01]">
              <h3 className="font-black text-xl tracking-tight">Recent Activity</h3>
              <button className="text-xs font-black text-zinc-500 hover:text-white uppercase tracking-widest transition-colors">Show All Records</button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-white/[0.01]">
                  <tr className="text-zinc-500 text-[10px] uppercase tracking-[0.2em] font-black">
                    <th className="px-8 py-5">Transaction Details</th>
                    <th className="px-8 py-5">Date</th>
                    <th className="px-8 py-5">Status</th>
                    <th className="px-8 py-5 text-right">Amount</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {transactions.map((t) => (
                    <tr key={t.id} className="hover:bg-white/[0.02] transition-all group">
                      <td className="px-8 py-6">
                        <div className="flex items-center gap-4">
                          <div className={`p-3 rounded-2xl bg-zinc-900 border border-white/5 group-hover:border-violet-500/30 transition-all`}>
                            {t.amount > 0 ? <ArrowUpRight size={18} className="text-emerald-400" /> : <ArrowDownLeft size={18} className="text-rose-400" />}
                          </div>
                          <div>
                            <p className="font-black text-sm group-hover:text-violet-400 transition-colors">{t.name}</p>
                            <p className="text-[10px] text-zinc-500 font-bold uppercase tracking-widest mt-0.5">{t.category}</p>
                          </div>
                        </div>
                      </td>
                      <td className="px-8 py-6 text-sm font-bold text-zinc-400">{t.date}</td>
                      <td className="px-8 py-6">
                        <span className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border ${t.status === 'Completed' ? 'bg-emerald-400/5 text-emerald-400 border-emerald-400/20' : 'bg-amber-400/5 text-amber-400 border-amber-400/20'}`}>
                          {t.status}
                        </span>
                      </td>
                      <td className={`px-8 py-6 text-right font-black tracking-tight ${t.amount > 0 ? 'text-emerald-400' : 'text-white'}`}>
                        {t.amount > 0 ? `+₹${t.amount.toFixed(2)}` : `-₹${Math.abs(t.amount).toFixed(2)}`}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Budget Progress Section */}
          <div className="lg:col-span-4 bg-[#171717] border border-white/5 p-8 rounded-[32px] shadow-xl">
            <div className="flex justify-between items-center mb-8">
              <h3 className="font-black text-xl tracking-tight">Active Budgets</h3>
              <button className="text-zinc-500 hover:text-white transition-colors"><Zap size={18}/></button>
            </div>
            <div className="space-y-8">
              {budgets.map((budget) => (
                <div key={budget.name} className="space-y-3">
                  <div className="flex justify-between items-end">
                    <span className="text-sm font-black uppercase tracking-widest text-zinc-400">{budget.name}</span>
                    <span className="text-xs font-black">{budget.progress}%</span>
                  </div>
                  <div className="h-2 w-full bg-zinc-900 rounded-full overflow-hidden border border-white/5">
                    <motion.div 
                      initial={{ width: 0 }} 
                      animate={{ width: `${budget.progress}%` }} 
                      transition={{ duration: 1, ease: 'easeOut' }}
                      className={`h-full bg-gradient-to-r ${budget.color}`}
                    />
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-10 p-6 bg-violet-600/10 border border-violet-500/20 rounded-2xl relative overflow-hidden group">
              <div className="absolute top-0 right-0 p-2 opacity-20 group-hover:rotate-12 transition-transform"><Target size={48}/></div>
              <p className="text-[10px] font-black uppercase tracking-[0.2em] text-violet-400 mb-2">Smart Suggestion</p>
              <p className="text-xs font-bold leading-relaxed text-zinc-300">
                You're spending 15% more on Entertainment this month. Consider adjusting your weekly limit.
              </p>
            </div>
          </div>
        </div>
      </main>

      {/* Floating Action Button */}
      <motion.button 
        onClick={() => setIsModalOpen(true)}
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        className="fixed bottom-10 right-10 bg-white text-black p-5 rounded-2xl shadow-[0_20px_50px_rgba(255,255,255,0.2)] z-50 transition-all hover:bg-zinc-200"
      >
        <Plus size={28} strokeWidth={3} />
      </motion.button>

      {/* New Transaction Modal */}
      <AnimatePresence>
        {isModalOpen && (
          <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsModalOpen(false)}
              className="absolute inset-0 bg-slate-950/60 backdrop-blur-sm"
            />
            <motion.div 
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 20 }}
              className="relative w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-8 shadow-2xl"
            >
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-xl font-bold">New Transaction</h2>
                <button onClick={() => setIsModalOpen(false)} className="text-slate-500 hover:text-white">
                  <X size={20} />
                </button>
              </div>
              <form className="space-y-4" onSubmit={(e) => { e.preventDefault(); setIsModalOpen(false); }}>
                <div>
                  <label className="block text-sm text-slate-400 mb-1">Amount</label>
                  <input type="number" className="w-full bg-slate-800 border border-slate-700 rounded-xl px-4 py-2.5 outline-none focus:border-indigo-500" placeholder="0.00" />
                </div>
                <div>
                  <label className="block text-sm text-slate-400 mb-1">Category</label>
                  <select className="w-full bg-slate-800 border border-slate-700 rounded-xl px-4 py-2.5 outline-none focus:border-indigo-500">
                    <option>Food</option>
                    <option>Rent</option>
                    <option>Salary</option>
                  </select>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <button 
                    type="button"
                    className="w-full py-3 bg-indigo-500 hover:bg-indigo-600 text-white font-bold rounded-xl transition-colors"
                  >
                    Income
                  </button>
                  <button 
                    type="button"
                    className="w-full py-3 bg-slate-800 hover:bg-slate-700 text-white font-bold rounded-xl transition-colors"
                  >
                    Expense
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default Dashboard;
