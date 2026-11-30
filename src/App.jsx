
import { useState } from "react";

import ProducerConsumer from "./components/ProducerConsumer";
import ReadersWriters from "./components/ReadersWriters";

const modules = [
  {
    id: 1,
    title: "Process & Thread Simulator",
    shortTitle: "Process & Thread",
    sidebarIcon: "⚙",
    description: "PCB/TCB, state transitions, context switch, live table",
    details: [
      "Create and manage processes",
      "Explore process states and transitions",
      "Understand context switching and thread control"
    ]
  },
  {
    id: 2,
    title: "CPU Scheduling Laboratory",
    shortTitle: "CPU Scheduling",
    sidebarIcon: "📊",
    description: "FCFS, SJF, RR, Priority, MLFQ with Gantt charts",
    details: [
      "Compare FCFS, SJF, Round Robin and Priority scheduling",
      "Visualize execution with a Gantt chart",
      "Calculate waiting time and turnaround time"
    ]
  },
  {
    id: 3,
    title: "Synchronization Playground",
    shortTitle: "Synchronization",
    sidebarIcon: "🔒",
    description: "Explore four classical synchronization problems",
    details: []
  },
  {
    id: 4,
    title: "Deadlock Analyzer",
    shortTitle: "Deadlock Analyzer",
    sidebarIcon: "💀",
    description: "Resource Allocation Graph, Banker's Algorithm, safe sequence",
    details: [
      "Build a Resource Allocation Graph",
      "Run the Banker's Algorithm",
      "Find safe sequences and detect unsafe states"
    ]
  },
  {
    id: 5,
    title: "Memory Management",
    shortTitle: "Memory Mgmt",
    sidebarIcon: "🧠",
    description: "First/Best/Worst Fit, fragmentation, compaction",
    details: [
      "Try First Fit, Best Fit and Worst Fit allocation",
      "Observe internal and external fragmentation",
      "View memory maps and compaction"
    ]
  },
  {
    id: 6,
    title: "Virtual Memory",
    shortTitle: "Virtual Memory",
    sidebarIcon: "📄",
    description: "Page table, FIFO/LRU/Optimal/Clock replacement",
    details: [
      "Explore page tables and address translation",
      "Simulate FIFO, LRU, Optimal and Clock",
      "Compare page faults across algorithms"
    ]
  },
  {
    id: 7,
    title: "Mini File System",
    shortTitle: "File System",
    sidebarIcon: "📁",
    description: "FAT-based virtual disk, shell commands, directory tree",
    details: [
      "Explore a FAT-based virtual disk",
      "Try basic shell and file commands",
      "Browse a directory tree and analyze block I/O"
    ]
  }
];

const synchronizationModules = [
  {
    id: 1,
    title: "Producer–Consumer",
    description: "Understand buffer management, semaphores and mutual exclusion.",
    icon: "📦",
    component: "producer"
  },
  {
    id: 2,
    title: "Readers–Writers",
    description: "Explore shared data access and writer-priority synchronization.",
    icon: "📖",
    component: "readers"
  },
  {
    id: 3,
    title: "Dining Philosophers",
    description: "Understand deadlock prevention and shared resource management.",
    icon: "🍽️",
    component: "dining"
  },
  {
    id: 4,
    title: "Sleeping Barber",
    description: "Explore semaphores, waiting queues and process synchronization.",
    icon: "💈",
    component: "barber"
  }
];

function Sidebar({ activeModule, onSelect }) {
  return (
    <aside className="flex min-h-screen w-full flex-col border-b border-slate-700 bg-slate-800 text-slate-200 md:w-[190px] md:shrink-0 md:border-b-0 md:border-r">

      <div className="border-b border-slate-700 px-4 py-5">
        <h1 className="text-sm font-bold tracking-tight text-blue-400">
          Operating System Simulator
        </h1>
        <p className="mt-1 text-[10px] text-slate-400">
          Interactive Learning Lab
        </p>
      </div>

      <nav className="flex gap-1 overflow-x-auto p-2 md:flex-col md:gap-2 md:overflow-visible md:pt-3">

        {modules.map((module) => {
          const isActive = activeModule?.id === module.id;

          return (
            <button
              key={module.id}
              type="button"
              onClick={() => onSelect(module)}
              className={`flex min-w-max items-center gap-3 rounded-md px-2 py-3 text-left text-[11px] transition-colors md:w-full ${
                isActive
                  ? "bg-slate-700 text-white"
                  : "text-slate-300 hover:bg-slate-700/70 hover:text-white"
              }`}
            >
              <span className="w-5 text-center text-sm">
                {module.sidebarIcon}
              </span>

              <span className="flex-1">{module.shortTitle}</span>

              <span className="text-[10px] text-slate-400">
                {module.id}
              </span>
            </button>
          );
        })}

      </nav>
    </aside>
  );
}

function ModuleCard({ module, onClick }) {
  return (
    <button
      type="button"
      onClick={() => onClick(module)}
      className="group flex min-h-[105px] w-full items-start gap-3 rounded-xl border border-slate-700 bg-slate-800/90 p-4 text-left transition duration-200 hover:-translate-y-1 hover:border-blue-500/60 hover:bg-slate-800"
    >
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-blue-500/10 text-lg font-bold text-blue-400">
        {module.id}
      </span>

      <span className="min-w-0">
        <span className="block text-sm font-semibold text-slate-100 group-hover:text-blue-400">
          {module.title}
        </span>

        <span className="mt-2 block text-xs leading-relaxed text-slate-400">
          {module.description}
        </span>
      </span>
    </button>
  );
}

function SubmoduleCard({ submodule, onClick }) {
  return (
    <button
      type="button"
      onClick={() => onClick(submodule)}
      className="group flex w-full items-center gap-4 rounded-xl border border-slate-700 bg-slate-800 p-5 text-left transition duration-200 hover:-translate-y-1 hover:border-blue-500/60 hover:bg-slate-800/80"
    >
      <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-blue-500/10 text-2xl">
        {submodule.icon}
      </span>

      <span className="min-w-0 flex-1">
        <span className="block text-sm font-semibold text-slate-100 group-hover:text-blue-400">
          {submodule.title}
        </span>

        <span className="mt-1 block text-xs leading-relaxed text-slate-400">
          {submodule.description}
        </span>
      </span>

      <span className="text-xl text-slate-500 transition group-hover:translate-x-1 group-hover:text-blue-400">
        →
      </span>
    </button>
  );
}

function ModuleDetails({ module, onBack }) {
  return (
    <section className="mt-7 rounded-xl border border-slate-700 bg-slate-800/70 p-6">

      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs text-slate-400">
            Selected learning module
          </p>
          <h2 className="mt-1 text-xl font-semibold text-slate-100">
            {module.title}
          </h2>
        </div>

        <button
          onClick={onBack}
          className="rounded-md border border-slate-600 px-3 py-2 text-xs text-slate-300 hover:bg-slate-700"
        >
          Back to modules
        </button>
      </div>

      <p className="mt-5 text-sm text-slate-400">
        {module.description}
      </p>

      <h3 className="mt-6 text-xs font-semibold uppercase tracking-wider text-slate-300">
        In this module
      </h3>

      <ul className="mt-4 space-y-3">
        {module.details.map((detail) => (
          <li key={detail} className="flex gap-2 text-sm text-slate-300">
            <span className="text-blue-400">•</span>
            {detail}
          </li>
        ))}
      </ul>

      <div className="mt-6 rounded-lg border border-blue-500/20 bg-blue-500/5 p-4 text-xs text-slate-400">
        This learning module is ready for its simulator implementation.
      </div>

    </section>
  );
}

function SynchronizationMenu({ onSelect, onBack }) {
  return (
    <section className="mt-7">

      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs text-blue-400">
            MODULE 03 / SUBMODULES
          </p>

          <h2 className="mt-2 text-xl font-bold text-slate-100">
            Synchronization Playground
          </h2>

          <p className="mt-2 text-sm text-slate-400">
            Select a synchronization problem to start its simulator.
          </p>
        </div>

        <button
          onClick={onBack}
          className="rounded-md border border-slate-600 px-3 py-2 text-xs text-slate-300 hover:bg-slate-700"
        >
          ← Back to modules
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {synchronizationModules.map((submodule) => (
          <SubmoduleCard
            key={submodule.id}
            submodule={submodule}
            onClick={onSelect}
          />
        ))}
      </div>

    </section>
  );
}

function SynchronizationSimulator({ submodule, onBack }) {
  return (
    <section className="mt-7">

      <div className="mb-6 rounded-xl border border-slate-700 bg-slate-800/70 p-5">

        <div className="flex flex-wrap items-center justify-between gap-3">

          <div className="flex items-center gap-3">
            <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-blue-500/10 text-2xl">
              {submodule.icon}
            </span>

            <div>
              <p className="text-xs text-blue-400">
                SYNCHRONIZATION / SIMULATOR
              </p>

              <h2 className="mt-1 text-lg font-semibold text-slate-100">
                {submodule.title}
              </h2>
            </div>
          </div>

          <button
            onClick={onBack}
            className="rounded-md border border-slate-600 px-3 py-2 text-xs text-slate-300 hover:bg-slate-700"
          >
            ← Back to problems
          </button>

        </div>

        <p className="mt-4 text-xs text-slate-400">
          {submodule.description}
        </p>

      </div>

      {submodule.component === "producer" && (
        <ProducerConsumer />
      )}

      {submodule.component === "readers" && (
        <ReadersWriters />
      )}

      {submodule.component === "dining" && (
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-6">
          <h3 className="text-lg font-semibold text-slate-100">
            Dining Philosophers Simulator
          </h3>
          <p className="mt-3 text-sm text-slate-400">
            The Flask backend is implemented and tested. The interactive frontend for this problem is the next step.
          </p>
        </div>
      )}

      {submodule.component === "barber" && (
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-6">
          <h3 className="text-lg font-semibold text-slate-100">
            Sleeping Barber Simulator
          </h3>
          <p className="mt-3 text-sm text-slate-400">
            The Flask backend is implemented and tested. The interactive frontend for this problem is the next step.
          </p>
        </div>
      )}

    </section>
  );
}

export default function App() {
  const [activeModule, setActiveModule] = useState(null);
  const [selectedSubmodule, setSelectedSubmodule] = useState(null);

  const handleSelectModule = (module) => {
    setActiveModule(module);
    setSelectedSubmodule(null);
  };

  const handleBackToModules = () => {
    setActiveModule(null);
    setSelectedSubmodule(null);
  };

  const handleBackToSubmodules = () => {
    setSelectedSubmodule(null);
  };

  return (
    <div className="min-h-screen bg-[#0d1728] font-sans text-slate-100 md:flex">

      <Sidebar
        activeModule={activeModule}
        onSelect={handleSelectModule}
      />

      <main className="min-w-0 flex-1 px-5 py-7 sm:px-8 md:px-10 md:py-8">

        <div className="mx-auto max-w-[1050px]">

          <header>
            <p className="text-xs font-medium uppercase tracking-wider text-blue-400">
              Interactive Learning Lab
            </p>

            <h1 className="mt-2 text-2xl font-bold tracking-tight text-slate-100 sm:text-3xl">
              {selectedSubmodule
                ? selectedSubmodule.title
                : activeModule
                  ? activeModule.title
                  : "Operating System Simulator"}
            </h1>

            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              {selectedSubmodule
                ? selectedSubmodule.description
                : activeModule
                  ? activeModule.description
                  : "An interactive, visual laboratory for learning operating system concepts. Choose a module to begin."}
            </p>
          </header>

          {!activeModule && (
            <section className="mt-8">
              <div className="mb-5">
                <h2 className="text-sm font-semibold text-slate-200">
                  Learning Modules
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Choose a topic to explore.
                </p>
              </div>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                {modules.map((module) => (
                  <ModuleCard
                    key={module.id}
                    module={module}
                    onClick={handleSelectModule}
                  />
                ))}
              </div>
            </section>
          )}

          {activeModule?.id === 3 && !selectedSubmodule && (
            <SynchronizationMenu
              onSelect={setSelectedSubmodule}
              onBack={handleBackToModules}
            />
          )}

          {activeModule?.id === 3 && selectedSubmodule && (
            <SynchronizationSimulator
              submodule={selectedSubmodule}
              onBack={handleBackToSubmodules}
            />
          )}

          {activeModule && activeModule.id !== 3 && (
            <ModuleDetails
              module={activeModule}
              onBack={handleBackToModules}
            />
          )}

        </div>
      </main>
    </div>
  );
}
