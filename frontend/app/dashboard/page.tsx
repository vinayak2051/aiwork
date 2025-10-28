'use client';

import { useEffect, useState } from 'react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { api } from '@/lib/api';
import Link from 'next/link';

export default function DashboardPage() {
  const [stats, setStats] = useState<any>(null);
  const [agents, setAgents] = useState<any[]>([]);
  const [recentTasks, setRecentTasks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [taskStats, agentsList, tasks] = await Promise.all([
        api.getTaskStats(),
        api.listAgents(),
        api.listTasks(0, 5),
      ]);

      setStats(taskStats);
      setAgents(agentsList.agents || []);
      setRecentTasks(tasks);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Welcome to your AI Agents Platform</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white">
            <div className="text-sm font-medium opacity-90">Total Tasks</div>
            <div className="text-3xl font-bold mt-2">{stats?.total || 0}</div>
          </Card>
          <Card className="bg-gradient-to-br from-green-500 to-green-600 text-white">
            <div className="text-sm font-medium opacity-90">Completed</div>
            <div className="text-3xl font-bold mt-2">{stats?.completed || 0}</div>
          </Card>
          <Card className="bg-gradient-to-br from-yellow-500 to-yellow-600 text-white">
            <div className="text-sm font-medium opacity-90">Running</div>
            <div className="text-3xl font-bold mt-2">{stats?.running || 0}</div>
          </Card>
          <Card className="bg-gradient-to-br from-red-500 to-red-600 text-white">
            <div className="text-sm font-medium opacity-90">Failed</div>
            <div className="text-3xl font-bold mt-2">{stats?.failed || 0}</div>
          </Card>
        </div>

        {/* Available Agents */}
        <Card title="Available Agents" subtitle="Click on an agent to start using it">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {agents.map((agent) => (
              <Link
                key={agent.agent_type}
                href={`/agents/${agent.agent_type}`}
                className="p-4 border border-gray-200 rounded-lg hover:border-blue-500 hover:shadow-md transition-all"
              >
                <h3 className="font-semibold text-gray-900 capitalize">
                  {agent.agent_type.replace(/_/g, ' ')}
                </h3>
                <p className="text-sm text-gray-600 mt-1">{agent.description}</p>
                <div className="mt-3">
                  <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                    agent.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {agent.available ? 'Available' : 'Unavailable'}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </Card>

        {/* Recent Tasks */}
        <Card title="Recent Tasks" subtitle="Your latest agent executions">
          {recentTasks.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No tasks yet. Start by using an agent!</p>
          ) : (
            <div className="space-y-3">
              {recentTasks.map((task) => (
                <div
                  key={task.id}
                  className="flex items-center justify-between p-4 border border-gray-200 rounded-lg"
                >
                  <div>
                    <h4 className="font-medium text-gray-900">{task.name}</h4>
                    <p className="text-sm text-gray-600 capitalize">
                      {task.agent_type.replace(/_/g, ' ')}
                    </p>
                  </div>
                  <div className="text-right">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${
                      task.status === 'completed' ? 'bg-green-100 text-green-800' :
                      task.status === 'running' ? 'bg-blue-100 text-blue-800' :
                      task.status === 'failed' ? 'bg-red-100 text-red-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {task.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
          <div className="mt-4">
            <Link href="/tasks">
              <Button variant="ghost" className="w-full">View All Tasks</Button>
            </Link>
          </div>
        </Card>
      </div>
    </DashboardLayout>
  );
}
