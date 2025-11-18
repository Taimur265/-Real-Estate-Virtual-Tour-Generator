import React from 'react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import toast from 'react-hot-toast';
import {
  PlayIcon,
  TrashIcon,
  ArrowDownTrayIcon,
  ShareIcon,
} from '@heroicons/react/24/outline';
import { toursAPI } from '../services/api';

export default function Tours() {
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery('tours', () => toursAPI.list(1, 50));

  const deleteMutation = useMutation((id: number) => toursAPI.delete(id), {
    onSuccess: () => {
      queryClient.invalidateQueries('tours');
      toast.success('Tour deleted');
    },
    onError: () => {
      toast.error('Failed to delete tour');
    },
  });

  const tours = data?.data?.items || [];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'processing':
        return 'bg-yellow-100 text-yellow-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="px-4 sm:px-0">
      <div className="sm:flex sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Virtual Tours</h1>
          <p className="mt-1 text-sm text-gray-500">
            View and manage your generated virtual tours
          </p>
        </div>
      </div>

      {isLoading ? (
        <div className="mt-8 text-center">Loading...</div>
      ) : tours.length === 0 ? (
        <div className="mt-8 text-center">
          <p className="text-gray-500">No tours yet</p>
          <p className="mt-2 text-sm text-gray-400">
            Generate a tour from one of your properties
          </p>
        </div>
      ) : (
        <div className="mt-8 overflow-hidden rounded-lg bg-white shadow">
          <ul className="divide-y divide-gray-200">
            {tours.map((tour: any) => (
              <li key={tour.id} className="p-6">
                <div className="flex items-center justify-between">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center space-x-3">
                      <h3 className="truncate text-lg font-medium text-gray-900">
                        {tour.title}
                      </h3>
                      <span
                        className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${getStatusColor(
                          tour.status
                        )}`}
                      >
                        {tour.status}
                      </span>
                    </div>
                    <div className="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                      <span>{tour.view_count} views</span>
                      <span>{tour.share_count} shares</span>
                      {tour.duration && (
                        <span>{Math.round(tour.duration)}s duration</span>
                      )}
                      <span>Style: {tour.style_type}</span>
                    </div>
                  </div>
                  <div className="ml-4 flex items-center space-x-2">
                    {tour.status === 'completed' && (
                      <>
                        <a
                          href={tour.video_url || `/outputs/${tour.id}/tour_${tour.id}.mp4`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center rounded-md bg-primary-600 px-3 py-2 text-sm font-semibold text-white hover:bg-primary-500"
                        >
                          <PlayIcon className="mr-1 h-4 w-4" />
                          Play
                        </a>
                        <a
                          href={tour.video_url || `/outputs/${tour.id}/tour_${tour.id}.mp4`}
                          download
                          className="inline-flex items-center rounded-md bg-gray-100 px-3 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-200"
                        >
                          <ArrowDownTrayIcon className="h-4 w-4" />
                        </a>
                        <button
                          onClick={() => {
                            navigator.clipboard.writeText(
                              window.location.origin + `/api/tours/${tour.id}/view`
                            );
                            toast.success('Link copied!');
                          }}
                          className="inline-flex items-center rounded-md bg-gray-100 px-3 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-200"
                        >
                          <ShareIcon className="h-4 w-4" />
                        </button>
                      </>
                    )}
                    <button
                      onClick={() => {
                        if (confirm('Delete this tour?')) {
                          deleteMutation.mutate(tour.id);
                        }
                      }}
                      className="inline-flex items-center rounded-md bg-red-100 px-3 py-2 text-sm font-semibold text-red-600 hover:bg-red-200"
                    >
                      <TrashIcon className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
