import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { PlusIcon, TrashIcon } from '@heroicons/react/24/outline';
import { propertiesAPI } from '../services/api';

interface PropertyForm {
  title: string;
  address: string;
  city: string;
  state: string;
  zip_code: string;
  price?: number;
  bedrooms?: number;
  bathrooms?: number;
  square_feet?: number;
  description?: string;
}

export default function Properties() {
  const [showModal, setShowModal] = useState(false);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery('properties', () =>
    propertiesAPI.list(1, 50)
  );

  const createMutation = useMutation(
    (data: PropertyForm) => propertiesAPI.create(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('properties');
        setShowModal(false);
        toast.success('Property created successfully');
        reset();
      },
      onError: () => {
        toast.error('Failed to create property');
      },
    }
  );

  const deleteMutation = useMutation(
    (id: number) => propertiesAPI.delete(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('properties');
        toast.success('Property deleted');
      },
      onError: () => {
        toast.error('Failed to delete property');
      },
    }
  );

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<PropertyForm>();

  const properties = data?.data?.items || [];

  const onSubmit = (data: PropertyForm) => {
    createMutation.mutate(data);
  };

  return (
    <div className="px-4 sm:px-0">
      <div className="sm:flex sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Properties</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your property listings and create virtual tours
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="mt-4 sm:mt-0 inline-flex items-center rounded-md bg-primary-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-primary-500"
        >
          <PlusIcon className="mr-2 h-5 w-5" />
          Add Property
        </button>
      </div>

      {isLoading ? (
        <div className="mt-8 text-center">Loading...</div>
      ) : properties.length === 0 ? (
        <div className="mt-8 text-center">
          <p className="text-gray-500">No properties yet</p>
          <button
            onClick={() => setShowModal(true)}
            className="mt-4 text-primary-600 hover:text-primary-500"
          >
            Add your first property
          </button>
        </div>
      ) : (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {properties.map((property: any) => (
            <div
              key={property.id}
              className="overflow-hidden rounded-lg bg-white shadow"
            >
              <div className="h-48 bg-gray-200">
                {property.images?.[0] ? (
                  <img
                    src={property.images[0].url || `/uploads/${property.id}/${property.images[0].filename}`}
                    alt={property.title}
                    className="h-full w-full object-cover"
                  />
                ) : (
                  <div className="flex h-full items-center justify-center text-gray-400">
                    No images
                  </div>
                )}
              </div>
              <div className="p-4">
                <h3 className="text-lg font-medium text-gray-900">
                  {property.title}
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  {property.address}, {property.city}
                </p>
                {property.price && (
                  <p className="mt-2 text-lg font-semibold text-gray-900">
                    ${property.price.toLocaleString()}
                  </p>
                )}
                <div className="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                  {property.bedrooms && <span>{property.bedrooms} beds</span>}
                  {property.bathrooms && <span>{property.bathrooms} baths</span>}
                  {property.square_feet && (
                    <span>{property.square_feet.toLocaleString()} sqft</span>
                  )}
                </div>
                <div className="mt-4 flex space-x-2">
                  <Link
                    to={`/properties/${property.id}`}
                    className="flex-1 rounded-md bg-primary-600 px-3 py-2 text-center text-sm font-semibold text-white hover:bg-primary-500"
                  >
                    Manage
                  </Link>
                  <button
                    onClick={() => {
                      if (confirm('Delete this property?')) {
                        deleteMutation.mutate(property.id);
                      }
                    }}
                    className="rounded-md bg-red-100 px-3 py-2 text-sm font-semibold text-red-600 hover:bg-red-200"
                  >
                    <TrashIcon className="h-5 w-5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add Property Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex min-h-screen items-end justify-center px-4 pb-20 pt-4 text-center sm:block sm:p-0">
            <div
              className="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity"
              onClick={() => setShowModal(false)}
            />
            <div className="inline-block transform overflow-hidden rounded-lg bg-white text-left align-bottom shadow-xl transition-all sm:my-8 sm:w-full sm:max-w-lg sm:align-middle">
              <form onSubmit={handleSubmit(onSubmit)}>
                <div className="bg-white px-4 pb-4 pt-5 sm:p-6">
                  <h3 className="text-lg font-medium text-gray-900">
                    Add New Property
                  </h3>
                  <div className="mt-4 space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700">
                        Title
                      </label>
                      <input
                        {...register('title', { required: 'Title is required' })}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                      />
                      {errors.title && (
                        <p className="mt-1 text-sm text-red-600">{errors.title.message}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700">
                        Address
                      </label>
                      <input
                        {...register('address', { required: 'Address is required' })}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          City
                        </label>
                        <input
                          {...register('city', { required: 'City is required' })}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          State
                        </label>
                        <input
                          {...register('state', { required: 'State is required' })}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          ZIP Code
                        </label>
                        <input
                          {...register('zip_code', { required: 'ZIP is required' })}
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Price
                        </label>
                        <input
                          {...register('price', { valueAsNumber: true })}
                          type="number"
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                    </div>
                    <div className="grid grid-cols-3 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Beds
                        </label>
                        <input
                          {...register('bedrooms', { valueAsNumber: true })}
                          type="number"
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Baths
                        </label>
                        <input
                          {...register('bathrooms', { valueAsNumber: true })}
                          type="number"
                          step="0.5"
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">
                          Sq Ft
                        </label>
                        <input
                          {...register('square_feet', { valueAsNumber: true })}
                          type="number"
                          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
                        />
                      </div>
                    </div>
                  </div>
                </div>
                <div className="bg-gray-50 px-4 py-3 sm:flex sm:flex-row-reverse sm:px-6">
                  <button
                    type="submit"
                    disabled={createMutation.isLoading}
                    className="inline-flex w-full justify-center rounded-md bg-primary-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-primary-500 sm:ml-3 sm:w-auto"
                  >
                    {createMutation.isLoading ? 'Creating...' : 'Create'}
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowModal(false)}
                    className="mt-3 inline-flex w-full justify-center rounded-md bg-white px-3 py-2 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50 sm:mt-0 sm:w-auto"
                  >
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
