import { QueryClientProvider } from '@tanstack/react-query';
import { RouterProvider } from 'react-router';

import { queryClient } from '@app/lib/query-client';
import { router } from '@router/index';
import { ThemeProvider } from '@app/context/ThemeContext';
import { invoke } from "@tauri-apps/api/core";
import { useEffect } from 'react';

type PortStatus = { port: number; valid: boolean };

export default function App() {

  useEffect(() => {
    const getAnswer = async () => {
      try {
        const answer = await invoke<string>('hello');
        console.log(answer);
      } catch (error) {
        console.log(error)
      }
    }

    void getAnswer();
  }, [])


  useEffect(() => {
    const getAnswerEx2 = async () => {
      try {
        const answer = await invoke<PortStatus>('check_port', { request: { port: 8123 } });
        console.log(answer);
      } catch (error) {
        console.log(error)
      }
    }

    void getAnswerEx2();
  }, [])


  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider storageKey="studytron:theme">
        <RouterProvider router={router} />
      </ThemeProvider>
    </QueryClientProvider>
  );
}
