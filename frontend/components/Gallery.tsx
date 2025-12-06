'use client'

import { motion as m } from 'framer-motion'

export default function Gallery() {
  const designs = [
    {
      id: 1,
      title: 'Modern Living Room',
      style: 'Modern Fusion',
      room: 'Living Room',
      image: '🏡',
    },
    {
      id: 2,
      title: 'Cozy Bedroom',
      style: 'Traditional',
      room: 'Bedroom',
      image: '🛏️',
    },
    {
      id: 3,
      title: 'Contemporary Kitchen',
      style: 'Contemporary',
      room: 'Kitchen',
      image: '🍳',
    },
    {
      id: 4,
      title: 'Elegant Dining',
      style: 'Vintage',
      room: 'Dining Room',
      image: '🍽️',
    },
    {
      id: 5,
      title: 'Minimalist Office',
      style: 'Minimal',
      room: 'Office',
      image: '💼',
    },
    {
      id: 6,
      title: 'Spa Bathroom',
      style: 'Modern Fusion',
      room: 'Bathroom',
      image: '🚿',
    },
  ]

  return (
    <section id="gallery" className="section-padding bg-white">
      <div className="container-custom">
        <m.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Design Gallery
          </h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Explore beautiful interior designs created by our AI platform.
          </p>
        </m.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {designs.map((design, index) => (
            <m.div
              key={design.id}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
              className="card overflow-hidden group cursor-pointer"
            >
              <div className="aspect-video bg-gradient-to-br from-primary-100 to-secondary-100 rounded-lg flex items-center justify-center mb-4 group-hover:scale-105 transition-transform duration-300 overflow-hidden">
                <span className="text-6xl">{design.image}</span>
              </div>
              <h3 className="text-lg font-semibold mb-2">{design.title}</h3>
              <div className="flex items-center justify-between text-sm text-gray-600">
                <span className="bg-primary-50 px-3 py-1 rounded-full text-primary-600">
                  {design.style}
                </span>
                <span>{design.room}</span>
              </div>
            </m.div>
          ))}
        </div>

        <m.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mt-12"
        >
          <button className="btn-primary">View More Designs</button>
        </m.div>
      </div>
    </section>
  )
}
