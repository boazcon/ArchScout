import React, { useState, useEffect, useCallback } from 'react';
import Header from './components/Header';
import CatalogList from './components/CatalogList';
import DetailModal from './components/DetailModal';
import RecommendationFormModal from './components/RecommendationFormModal';
import RecommendationResultModal from './components/RecommendationResultModal';
import Toast from './components/Toast';
import {
  fetchArchitectures,
  fetchArchitectureById,
  triggerScrape,
  fetchRecommendation,
} from './services/apiService';

export default function App() {
  const [architectures, setArchitectures] = useState([]);
  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoadingList, setIsLoadingList] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [isScraping, setIsScraping] = useState(false);

  const [selectedId, setSelectedId] = useState(null);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [isLoadingDetail, setIsLoadingDetail] = useState(false);
  const [detailError, setDetailError] = useState(null);

  // Recommendation flow state
  const [showRecForm, setShowRecForm] = useState(false);
  const [isGeneratingRec, setIsGeneratingRec] = useState(false);
  const [recResult, setRecResult] = useState(null);

  const [toast, setToast] = useState(null);

  const showToast = (message, type = 'info') => {
    setToast({ message, type });
  };

  const loadArchitectures = useCallback(async (pageToLoad = 1, search = searchTerm, isReset = false) => {
    if (pageToLoad === 1 || isReset) {
      setIsLoadingList(true);
    } else {
      setIsLoadingMore(true);
    }

    try {
      const data = await fetchArchitectures(pageToLoad, 20, search);
      if (pageToLoad === 1 || isReset) {
        setArchitectures(data.items);
      } else {
        setArchitectures((prev) => [...prev, ...data.items]);
      }
      setTotalCount(data.total);
      setHasMore(data.has_more);
      setPage(data.page);
    } catch (err) {
      showToast(err.message || 'Failed to load architecture catalog', 'error');
    } finally {
      setIsLoadingList(false);
      setIsLoadingMore(false);
    }
  }, [searchTerm]);

  useEffect(() => {
    loadArchitectures(1, '', true);
  }, []);

  const handleSearchChange = (term) => {
    setSearchTerm(term);
    loadArchitectures(1, term, true);
  };

  const handleLoadMore = () => {
    if (hasMore && !isLoadingList && !isLoadingMore) {
      loadArchitectures(page + 1, searchTerm, false);
    }
  };

  const handleScrapeTrigger = async () => {
    if (isScraping) return;
    setIsScraping(true);
    showToast('Architecture discovery process started in background...', 'info');

    try {
      await triggerScrape();
      showToast('Scraper active. Auto-refreshing catalog as items are discovered...', 'info');

      const initialTotal = totalCount;
      let attempts = 0;
      const pollInterval = setInterval(async () => {
        attempts += 1;
        try {
          const freshData = await fetchArchitectures(1, 20, searchTerm);
          if (freshData.total > initialTotal) {
            const added = freshData.total - initialTotal;
            showToast(`✨ ${added} new architecture(s) discovered and added!`, 'success');
            setArchitectures(freshData.items);
            setTotalCount(freshData.total);
            setHasMore(freshData.has_more);
            setPage(1);
            clearInterval(pollInterval);
            setIsScraping(false);
          } else if (attempts >= 8) {
            clearInterval(pollInterval);
            setIsScraping(false);
          }
        } catch (e) {
          if (attempts >= 8) {
            clearInterval(pollInterval);
            setIsScraping(false);
          }
        }
      }, 4000);
    } catch (err) {
      showToast(err.message || 'Failed to trigger architecture discovery', 'error');
      setIsScraping(false);
    }
  };


  const handleSelectArchitecture = async (id) => {
    setSelectedId(id);
    setSelectedDetail(null);
    setDetailError(null);
    setIsLoadingDetail(true);

    try {
      const data = await fetchArchitectureById(id);
      setSelectedDetail(data);
    } catch (err) {
      setDetailError(err.message || 'Failed to fetch architecture details');
    } finally {
      setIsLoadingDetail(false);
    }
  };

  const handleCloseDetailModal = () => {
    setSelectedId(null);
    setSelectedDetail(null);
    setDetailError(null);
  };

  const handleGenerateRecommendation = async (requirements) => {
    setIsGeneratingRec(true);
    try {
      const result = await fetchRecommendation(requirements);
      setShowRecForm(false);
      setRecResult(result);
      if (result.match_status === 'success') {
        showToast('Recommendation generated successfully!', 'success');
      } else {
        showToast(result.message || 'No candidate architecture found', 'info');
      }
    } catch (err) {
      showToast(err.message || 'Failed to generate recommendation', 'error');
    } finally {
      setIsGeneratingRec(false);
    }
  };

  return (
    <div className="app-layout">
      <Header
        isScraping={isScraping}
        onScrapeTrigger={handleScrapeTrigger}
        onOpenRecommendation={() => setShowRecForm(true)}
      />
      <main className="app-main">
        <CatalogList
          architectures={architectures}
          totalCount={totalCount}
          isLoading={isLoadingList}
          isLoadingMore={isLoadingMore}
          hasMore={hasMore}
          searchTerm={searchTerm}
          onSearchChange={handleSearchChange}
          onLoadMore={handleLoadMore}
          onSelectArchitecture={handleSelectArchitecture}
          onRefresh={() => loadArchitectures(1, searchTerm, true)}
        />
      </main>

      {/* Detail Inspection Modal */}
      {(selectedId || isLoadingDetail || detailError) && (
        <DetailModal
          detail={selectedDetail}
          isLoading={isLoadingDetail}
          error={detailError}
          onClose={handleCloseDetailModal}
        />
      )}

      {/* Recommendation Form Modal */}
      {showRecForm && (
        <RecommendationFormModal
          onSubmit={handleGenerateRecommendation}
          onClose={() => setShowRecForm(false)}
          isSubmitting={isGeneratingRec}
        />
      )}

      {/* Recommendation Result Modal */}
      {recResult && (
        <RecommendationResultModal
          result={recResult}
          onClose={() => setRecResult(null)}
          onViewFullTopology={(id) => handleSelectArchitecture(id)}
        />
      )}

      <Toast toast={toast} onClose={() => setToast(null)} />
    </div>
  );
}
