import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from 'react-query';
import toast from 'react-hot-toast';
import { propertiesAPI, toursAPI } from '../services/api';

const styleOptions = [
  { value: 'luxury', label: 'Luxury', description: 'Elegant and sophisticated' },
  { value: 'modern', label: 'Modern', description: 'Clean and contemporary' },
  { value: 'classic', label: 'Classic', description: 'Timeless and traditional' },
  { value: 'family', label: 'Family', description: 'Warm and inviting' },
  { value: 'investment', label: 'Investment', description: 'Professional and concise' },
  { value: 'cinematic', label: 'Cinematic', description: 'Dramatic and immersive' },
];

export default function TourGenerator() {
  const { propertyId } = useParams<{ propertyId: string }>();
  const navigate = useNavigate();

  const [settings, setSettings] = useState({
    style_type: 'modern',
    include_branding: true,
    include_audio: true,
    feature_emphasis: [] as string[],
  });

  const { data: propertyData, isLoading: loadingProperty } = useQuery(
    ['property', propertyId],
    () => propertiesAPI.get(Number(propertyId))
  );

  const { data: analysisData, isLoading: loadingAnalysis } = useQuery(
    ['tourAnalysis', propertyId],
    () => toursAPI.analyze(Number(propertyId)),
    {
      enabled: !!propertyData,
    }
  );

  const generateMutation = useMutation(
    () =>
      toursAPI.generate({
        property_id: Number(propertyId),
        ...settings,
      }),
    {
      onSuccess: () => {
        toast.success('Tour generation started!');
        navigate('/tours');
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to generate tour');
      },
    }
  );

  if (loadingProperty) {
    return <div className="text-center">Loading property...</div>;
  }

  const property = propertyData?.data;
  const analysis = analysisData?.data;

  if (!property) {
    return <div className="text-center">Property not found</div>;
  }

  return (
    <div className="px-4 sm:px-0">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Generate Virtual Tour</h1>
        <p className="mt-1 text-sm text-gray-500">
          Configure and generate a virtual tour for {property.title}
        </p>
      </div>

      <div className="grid gap-8 lg:grid-cols-3">
        {/* Settings */}
        <div className="lg:col-span-2 space-y-6">
          {/* Style Selection */}
          <div className="rounded-lg bg-white p-6 shadow">
            <h2 className="text-lg font-medium text-gray-900">Tour Style</h2>
            <p className="mt-1 text-sm text-gray-500">
              Choose the presentation style for your tour
            </p>
            <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {styleOptions.map((style) => (
                <label
                  key={style.value}
                  className={`relative flex cursor-pointer rounded-lg border p-4 ${
                    settings.style_type === style.value
                      ? 'border-primary-600 bg-primary-50'
                      : 'border-gray-300 hover:border-gray-400'
                  }`}
                >
                  <input
                    type="radio"
                    name="style"
                    value={style.value}
                    checked={settings.style_type === style.value}
                    onChange={(e) =>
                      setSettings({ ...settings, style_type: e.target.value })
                    }
                    className="sr-only"
                  />
                  <div>
                    <p className="text-sm font-medium text-gray-900">
                      {style.label}
                    </p>
                    <p className="mt-1 text-xs text-gray-500">
                      {style.description}
                    </p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* Options */}
          <div className="rounded-lg bg-white p-6 shadow">
            <h2 className="text-lg font-medium text-gray-900">Options</h2>
            <div className="mt-4 space-y-4">
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={settings.include_branding}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      include_branding: e.target.checked,
                    })
                  }
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-3">
                  <span className="text-sm font-medium text-gray-900">
                    Include Branding
                  </span>
                  <p className="text-xs text-gray-500">
                    Add intro/outro with property details
                  </p>
                </span>
              </label>
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={settings.include_audio}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      include_audio: e.target.checked,
                    })
                  }
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="ml-3">
                  <span className="text-sm font-medium text-gray-900">
                    Include Background Music
                  </span>
                  <p className="text-xs text-gray-500">
                    Add ambient music and sounds
                  </p>
                </span>
              </label>
            </div>
          </div>

          {/* Feature Emphasis */}
          {analysis?.recommendations?.features_to_highlight && (
            <div className="rounded-lg bg-white p-6 shadow">
              <h2 className="text-lg font-medium text-gray-900">
                Features to Highlight
              </h2>
              <p className="mt-1 text-sm text-gray-500">
                Select features to emphasize in the tour
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                {analysis.recommendations.features_to_highlight.map(
                  (feature: string) => (
                    <label
                      key={feature}
                      className={`inline-flex cursor-pointer items-center rounded-full px-3 py-1 text-sm ${
                        settings.feature_emphasis.includes(feature)
                          ? 'bg-primary-100 text-primary-700'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      <input
                        type="checkbox"
                        checked={settings.feature_emphasis.includes(feature)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSettings({
                              ...settings,
                              feature_emphasis: [
                                ...settings.feature_emphasis,
                                feature,
                              ],
                            });
                          } else {
                            setSettings({
                              ...settings,
                              feature_emphasis: settings.feature_emphasis.filter(
                                (f) => f !== feature
                              ),
                            });
                          }
                        }}
                        className="sr-only"
                      />
                      {feature.replace(/_/g, ' ')}
                    </label>
                  )
                )}
              </div>
            </div>
          )}
        </div>

        {/* Preview & Generate */}
        <div>
          <div className="sticky top-4 rounded-lg bg-white p-6 shadow">
            <h2 className="text-lg font-medium text-gray-900">Summary</h2>
            <dl className="mt-4 space-y-3 text-sm">
              <div className="flex justify-between">
                <dt className="text-gray-500">Property</dt>
                <dd className="font-medium text-gray-900">{property.title}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">Images</dt>
                <dd className="font-medium text-gray-900">
                  {property.images?.length || 0}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">Style</dt>
                <dd className="font-medium text-gray-900 capitalize">
                  {settings.style_type}
                </dd>
              </div>
              {analysis && (
                <div className="flex justify-between">
                  <dt className="text-gray-500">Est. Duration</dt>
                  <dd className="font-medium text-gray-900">
                    {Math.round(analysis.estimated_duration)}s
                  </dd>
                </div>
              )}
            </dl>
            <button
              onClick={() => generateMutation.mutate()}
              disabled={
                generateMutation.isLoading || !property.images?.length
              }
              className="mt-6 w-full rounded-md bg-primary-600 px-4 py-3 text-sm font-semibold text-white shadow-sm hover:bg-primary-500 disabled:opacity-50"
            >
              {generateMutation.isLoading
                ? 'Generating...'
                : 'Generate Tour'}
            </button>
            {!property.images?.length && (
              <p className="mt-2 text-center text-xs text-red-600">
                Add images to the property first
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
