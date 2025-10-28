'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { logout, getUser, isSuperuser } from '@/lib/auth';
import { Button } from '@/components/ui/Button';

export const Navigation = () => {
  const pathname = usePathname();
  const user = getUser();
  const isAdmin = isSuperuser();

  const navItems = [
    { href: isAdmin ? '/admin' : '/dashboard', label: 'Dashboard' },
    { href: '/agents', label: 'Agents' },
    { href: '/leads', label: 'Leads' },
    { href: '/campaigns', label: 'Campaigns' },
    { href: '/tasks', label: 'Tasks' },
  ];

  if (isAdmin) {
    navItems.push({ href: '/admin/users', label: 'Users' });
  }

  return (
    <nav className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex">
            <div className="flex-shrink-0 flex items-center">
              <h1 className="text-xl font-bold text-blue-600">AI Agents</h1>
            </div>
            <div className="hidden sm:ml-8 sm:flex sm:space-x-4">
              {navItems.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`inline-flex items-center px-3 py-2 text-sm font-medium rounded-md ${
                    pathname === item.href
                      ? 'text-blue-600 bg-blue-50'
                      : 'text-gray-700 hover:text-blue-600 hover:bg-gray-50'
                  }`}
                >
                  {item.label}
                </Link>
              ))}
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <div className="text-sm">
              <p className="font-medium text-gray-900">{user?.full_name || user?.username}</p>
              {isAdmin && (
                <p className="text-xs text-blue-600 font-medium">Super Admin</p>
              )}
            </div>
            <Button variant="ghost" size="sm" onClick={logout}>
              Logout
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
};
