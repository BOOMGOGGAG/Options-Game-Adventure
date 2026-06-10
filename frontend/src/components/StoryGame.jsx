import { useState } from 'react';
import PropTypes from 'prop-types';

function StoryGame({ story, onNewStory }) {
  const [currentNodeId, setCurrentNodeId] = useState(null);

  const rootNodeId = story?.root_node?.id ?? null;
  const selectedNodeId = currentNodeId ?? rootNodeId;
  const currentNode = selectedNodeId != null && story?.all_nodes
    ? story.all_nodes[selectedNodeId]
    : null;

  const isEnding = currentNode?.is_ending ?? false;
  const isWinningEnding = currentNode?.is_winning_ending ?? false;
  const options = !isEnding && currentNode?.options?.length > 0
    ? currentNode.options
    : [];

  const chooseOption = (optionId) => {
    setCurrentNodeId(optionId);
  };

  const restartStory = () => {
    setCurrentNodeId(null);
  };

  return <div className="story-name">
    <header className="story-header">
      <h2>{story.title}</h2>
    </header>
    <div className="story-content">
      {currentNode && <div className="story-node">
        <p>{currentNode.content}</p>

        {isEnding ?
          <div className="story-ending">
            <h3>{isWinningEnding ? "Congratulations" : "The End"}</h3>
            {isWinningEnding ? "You reached a winning ending" : "Your adventure has ended."}
          </div>
          :
          <div className="story-options">
            <h3>What will you do?</h3>
            <div className="options-list">
              {options.map((option) => {
                return <button
                  key={option.node_id}
                  onClick={() => chooseOption(option.node_id)}
                  className="option-btn"
                >
                  {option.text}
                </button>
              })}
            </div>
          </div>
        }
      </div>}

      <div className="story-controls">
        <button onClick={restartStory} className="reset-btn">
          Restart Story
        </button>
      </div>

      {onNewStory && <button onClick={onNewStory} className="new-story-btn">
        New Story
      </button>}
    </div>
  </div>
}

StoryGame.propTypes = {
  story: PropTypes.shape({
    title: PropTypes.string.isRequired,
    root_node: PropTypes.shape({
      id: PropTypes.number.isRequired,
    }).isRequired,
    all_nodes: PropTypes.objectOf(
      PropTypes.shape({
        content: PropTypes.string,
        is_ending: PropTypes.bool,
        is_winning_ending: PropTypes.bool,
        options: PropTypes.arrayOf(
          PropTypes.shape({
            text: PropTypes.string,
            node_id: PropTypes.number,
          })
        ),
      })
    ).isRequired,
  }).isRequired,
  onNewStory: PropTypes.func,
};

export default StoryGame;
