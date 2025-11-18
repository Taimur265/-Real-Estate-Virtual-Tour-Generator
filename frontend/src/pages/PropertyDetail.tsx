import React, { useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';
import {
  PhotoIcon,
  TrashIcon,
  VideoCameraIcon,
  ArrowPathIcon,
} from '@heroicons/react/24/outline';
import { propertiesAPI } from '../services/api';

export default function PropertyDetail() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery(['property', id], () =>
    propertiesAPI.get(Number(id))
  );

  const uploadMutation = useMutation(
    (file: File) => propertiesAPI.uploadImage(Number(id), file),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['property', id]);
        toast.success('Image uploaded');
      },
      onError: () => {
        toast.error('Failed to upload image');
      },
    }
  );

  const deleteImageMutation = useMutation(
    (imageId: number) => propertiesAPI.deleteImage(Number(id), imageId),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['property', id]);
        toast.success('Image deleted');
      },
      onError: () => {
        toast.error('Failed to delete image');
      },
    }
  );

  const analyzeMutation = useMutation(
    () => propertiesAPI.analyze(Number(id)),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['property', id]);
        toast.success('Analysis complete');
      },
      onError: () => {
        toast.error('Analysis failed');
      },
    }
  );

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      acceptedFiles.forEach((file) => {
        uploadMutation.mutate(file);
      });
    },
    [uploadMutation]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.webp'],
    },
  });

  if (isLoading) {
    return <div className="text-center">Loading...</div>;
  }

  const property = data?.data;

  if (!property) {
    return <div className="text-center">Property not found</div>;
  }

  return (
    <div className="px-4 sm:px-0">
      <div className="sm:flex sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{property.title}</h1>
          <p className="mt-1 text-sm text-gray-500">
            {property.address}, {property.city}, {property.state} {property.zip_code}
          </p>
        </div>
        <div className="mt-4 flex space-x-3 sm:mt-0">
          <button
            onClick={() => analyzeMutation.mutate()}
            disabled={analyzeMutation.isLoading || !property.images?.length}
            className="inline-flex items-center rounded-md bg-gray-100 px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-200 disabled:opacity-50"
          >
            <ArrowPathIcon className={`mr-2 h-5 w-5 ${analyzeMutation.isLoading ? 'animate-spin' : ''}`} />
            Analyze
          </button>
          <Link
            to={`/tours/generate/${property.id}`}
            className="inline-flex items-center rounded-md bg-primary-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-primary-500"
          >
            <VideoCameraIcon className="mr-2 h-5 w-5" />
            Generate Tour
          </Link>
        </div>
      </div>

      {/* Property Details */}
      <div className="mt-6 rounded-lg bg-white p-6 shadow">
        <h2 className="text-lg font-medium text-gray-900">Details</h2>
        <dl className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {property.price && (
            <div>
              <dt className="text-sm text-gray-500">Price</dt>
              <dd className="text-lg font-semibold">
                ${property.price.toLocaleString()}
              </dd>
            </div>
          )}
          {property.bedrooms && (
            <div>
              <dt className="text-sm text-gray-500">Bedrooms</dt>
              <dd className="text-lg font-semibold">{property.bedrooms}</dd>
            </div>
          )}
          {property.bathrooms && (
            <div>
              <dt className="text-sm text-gray-500">Bathrooms</dt>
              <dd className="text-lg font-semibold">{property.bathrooms}</dd>
            </div>
          )}
          {property.square_feet && (
            <div>
              <dt className="text-sm text-gray-500">Square Feet</dt>
              <dd className="text-lg font-semibold">
                {property.square_feet.toLocaleString()}
              </dd>
            </div>
          )}
        </dl>
      </div>

      {/* Image Upload */}
      <div className="mt-6">
        <h2 className="text-lg font-medium text-gray-900">Property Images</h2>
        <div
          {...getRootProps()}
          className={`mt-4 flex cursor-pointer justify-center rounded-lg border-2 border-dashed px-6 py-10 ${
            isDragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-gray-400'
          }`}
        >
          <div className="text-center">
            <PhotoIcon className="mx-auto h-12 w-12 text-gray-400" />
            <div className="mt-4 flex text-sm leading-6 text-gray-600">
              <input {...getInputProps()} />
              <p>
                <span className="font-semibold text-primary-600">
                  Upload images
                </span>{' '}
                or drag and drop
              </p>
            </div>
            <p className="text-xs leading-5 text-gray-600">
              PNG, JPG, WEBP up to 10MB
            </p>
          </div>
        </div>
      </div>

      {/* Image Gallery */}
      {property.images?.length > 0 && (
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {property.images.map((image: any) => (
            <div
              key={image.id}
              className="group relative overflow-hidden rounded-lg bg-gray-100"
            >
              <img
                src={`/uploads/${property.id}/${image.filename}`}
                alt={image.caption || 'Property image'}
                className="h-48 w-full object-cover"
              />
              <div className="absolute inset-0 bg-black bg-opacity-0 transition-all group-hover:bg-opacity-40">
                <div className="absolute right-2 top-2 opacity-0 transition-opacity group-hover:opacity-100">
                  <button
                    onClick={() => {
                      if (confirm('Delete this image?')) {
                        deleteImageMutation.mutate(image.id);
                      }
                    }}
                    className="rounded-full bg-red-600 p-2 text-white hover:bg-red-700"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </button>
                </div>
              </div>
              <div className="p-3">
                <p className="text-sm font-medium text-gray-900">
                  {image.room_type?.replace('_', ' ') || 'Uncategorized'}
                </p>
                {image.quality_score && (
                  <p className="text-xs text-gray-500">
                    Quality: {Math.round(image.quality_score * 100)}%
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
