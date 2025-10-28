'use client';

import { useEffect, useState } from 'react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { Card } from '@/components/ui/Card';
import { api } from '@/lib/api';
import Link from 'next/link';

export default function AgentsPage() {
  const [agents, setAgents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    try {
      const response = await api.listAgents();
      setAgents(response.agents || []);
    } catch (error) {
      console.error('Failed to load agents:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Agents</h1>
          <p className="text-gray-600 mt-1">Select an agent to start automating your tasks</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {agents.map((agent) => (
            <Link key={agent.agent_type} href={`/agents/${agent.agent_type}`}>
              <Card className="h-full hover:shadow-lg transition-shadow cursor-pointer">
                <div className="flex items-start justify-between mb-4">
                  <h3 className="text-xl font-semibold text-gray-900 capitalize">
                    {agent.agent_type.replace(/_/g, ' ')}
                  </h3>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    agent.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {agent.available ? 'Available' : 'Unavailable'}
                  </span>
                </div>
                <p className="text-gray-600 mb-4">{agent.description}</p>
                {agent.capabilities && agent.capabilities.length > 0 && (
                  <div>
                    <p className="text-sm font-medium text-gray-700 mb-2">Capabilities:</p>
                    <ul className="space-y-1">
                      {agent.capabilities.slice(0, 3).map((capability: string, idx: number) => (
                        <li key={idx} className="text-sm text-gray-600 flex items-start">
                          <span className="text-blue-600 mr-2">•</span>
                          {capability}
                        </li>
                      ))}
                      {agent.capabilities.length > 3 && (
                        <li className="text-sm text-gray-500 italic">
                          +{agent.capabilities.length - 3} more...
                        </li>
                      )}
                    </ul>
                  </div>
                )}
              </Card>
            </Link>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
