import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

export default function AppLayout() {
  return (
    <div className="min-h-screen bg-surface-secondary flex">
      <Sidebar />
      <main className="flex-1 min-h-screen transition-all duration-300 flex flex-col">
        <div className="flex-1 p-6 md:p-8 lg:p-10 w-full max-w-[1600px] mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
