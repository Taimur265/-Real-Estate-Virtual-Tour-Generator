import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import {
  BuildingOfficeIcon,
  VideoCameraIcon,
  EyeIcon,
  ShareIcon,
} from '@heroicons/react/24/outline';
import { propertiesAPI, toursAPI } from '../services/api';
import { useAuthStore } from '../store/authStore';

export default function Dashboard() {
  const { user } = useAuthStore();

  const { data: propertiesData } = useQuery('properties', () =>
    propertiesAPI.list(1, 5)
  );

  const { data: toursData } = useQuery('tours', () =>
    toursAPI.list(1, 5)
  );

  const { data: stats } = useQuery('tourStats', () =>
    toursAPI.getStats()
  );

  const properties = propertiesData?.data?.items || [];
  const tours = toursData?.data?.items || [];
  const tourStats = stats?.data || {
    total_tours: 0,
    total_views: 0,
    total_shares: 0,
  };

  const statCards = [
    {
      name: 'Total Properties',
      value: propertiesData?.data?.total || 0,
      icon: BuildingOfficeIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Total Tours',
      value: tourStats.total_tours,
      icon: VideoCameraIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Total Views',
      value: tourStats.total_views,
      icon: EyeIcon,
      color: 'bg-purple-500',
    },
    {
      name: 'Total Shares',
      value: tourStats.total_shares,
      icon: ShareIcon,
      color: 'bg-yellow-500',
    },
  ];

  return (
    <div className="px-4 sm:px-0">
      <div className="sm:flex sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Welcome back, {user?.full_name}
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Here's an overview of your virtual tour activity
          </p>
        </div>
        <div className="mt-4 sm:mt-0">
          <Link
            to="/properties"
            className="inline-flex items-center rounded-md bg-primary-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-primary-500"
          >
            Add Property
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="mt-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => (
          <div
            key={stat.name}
            className="overflow-hidden rounded-lg bg-white px-4 py-5 shadow sm:p-6"
          >
            <div className="flex items-center">
              <div className={`flex-shrink-0 rounded-md p-3 ${stat.color}`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="truncate text-sm font-medium text-gray-500">
                    {stat.name}
                  </dt>
                  <dd className="text-lg font-semibold text-gray-900">
                    {stat.value}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-2">
        {/* Recent Properties */}
        <div className="overflow-hidden rounded-lg bg-white shadow">
          <div className="p-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-medium text-gray-900">
                Recent Properties
              </h2>
              <Link
                to="/properties"
                className="text-sm font-medium text-primary-600 hover:text-primary-500"
              >
                View all
              </Link>
            </div>
            <div className="mt-6 flow-root">
              <ul className="-my-5 divide-y divide-gray-200">
                {properties.length === 0 ? (
                  <li className="py-4 text-sm text-gray-500">
                    No properties yet. Add your first property to get started.
                  </li>
                ) : (
                  properties.map((property: any) => (
                    <li key={property.id} className="py-4">
                      <div className="flex items-center space-x-4">
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium text-gray-900">
                            {property.title}
                          </p>
                          <p className="truncate text-sm text-gray-500">
                            {property.address}, {property.city}
                          </p>
                        </div>
                        <Link
                          to={`/properties/${property.id}`}
                          className="inline-flex items-center rounded-md bg-white px-2.5 py-1.5 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50"
                        >
                          View
                        </Link>
                      </div>
                    </li>
                  ))
                )}
              </ul>
            </div>
          </div>
        </div>

        {/* Recent Tours */}
        <div className="overflow-hidden rounded-lg bg-white shadow">
          <div className="p-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-medium text-gray-900">Recent Tours</h2>
              <Link
                to="/tours"
                className="text-sm font-medium text-primary-600 hover:text-primary-500"
              >
                View all
              </Link>
            </div>
            <div className="mt-6 flow-root">
              <ul className="-my-5 divide-y divide-gray-200">
                {tours.length === 0 ? (
                  <li className="py-4 text-sm text-gray-500">
                    No tours yet. Generate your first tour from a property.
                  </li>
                ) : (
                  tours.map((tour: any) => (
                    <li key={tour.id} className="py-4">
                      <div className="flex items-center space-x-4">
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium text-gray-900">
                            {tour.title}
                          </p>
                          <p className="truncate text-sm text-gray-500">
                            {tour.view_count} views • {tour.status}
                          </p>
                        </div>
                        <span
                          className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                            tour.status === 'completed'
                              ? 'bg-green-100 text-green-800'
                              : tour.status === 'processing'
                              ? 'bg-yellow-100 text-yellow-800'
                              : 'bg-gray-100 text-gray-800'
                          }`}
                        >
                          {tour.status}
                        </span>
                      </div>
                    </li>
                  ))
                )}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
